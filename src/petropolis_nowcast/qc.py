"""Controle de qualidade (QC) da chuva horária — ADR 0006 (pesquisa 004; limiares de referência: Meira 2021, pesq. 005).

Regras fixas (ADR 0006):
1. O dado bruto nunca é alterado: o QC devolve FLAGS (motivos) ao lado dos valores.
2. Valor alto nunca é invalidado automaticamente — vai para revisão; só é invalidado se as vizinhas o contradizem.
3. Os eventos de 15/02 e 20/03/2022 são teste obrigatório (ver `teste_eventos_conhecidos`).

Entrada: tabela horária H (linhas = hora UTC, colunas = estações de QUALQUER rede) e tabela de estações (lat/lon).
Vizinhas = estações a até `RAIO_VIZ` km, de qualquer rede (redes diferentes = equipamentos independentes).

Flags que INVALIDAM a hora:
- negativo           : valor < 0
- zero_falso         : estação ~seca (< ZERO_MAX) enquanto ≥ 2 vizinhas marcam ≥ VIZ_CHUVA e a mediana delas ≥ VIZ_CHUVA
- pico_isolado       : estação ≥ PICO_MIN enquanto TODAS as vizinhas (≥ 2) marcam < VIZ_SECA, ou
                       estação ≥ PICO_RELATIVO_MIN e > PICO_RAZAO × o máximo das vizinhas
- subcaptacao_mes    : no mês, a estação somou < RAZAO_MIN da mediana das vizinhas (entupimento, defeito)
- repeticao          : o mesmo valor > 0 repetido por ≥ REPET_H horas seguidas com as vizinhas secas
                       (funil entupido "pingando" — em geral 0,2 mm a cada hora)
Flags INFORMATIVAS (não invalidam):
- sem_vizinhas       : menos de 2 vizinhas com dado — checagens por vizinha não puderam ser feitas
- revisar            : ≥ REVISAR_MIN mm/h sem outra flag — valor alto plausível, fica para revisão manual
"""
import numpy as np
import pandas as pd

from .dados import distancia_km

RAIO_VIZ = 6.0       # km
ZERO_MAX = 0.5       # mm/h
VIZ_CHUVA = 10.0     # mm/h
PICO_MIN = 20.0      # mm/h
VIZ_SECA = 2.0       # mm/h
RAZAO_MIN = 0.5
MES_MIN_VIZ = 50.0   # mm no mês nas vizinhas, para o teste de subcaptação valer
REPET_H = 4
PICO_RELATIVO_MIN = 50.0   # mm/h
PICO_RAZAO = 10            # ...e mais de 10x o máximo de todas as vizinhas
REVISAR_MIN = 40.0   # mm/h (limiar crítico DRM-RJ / ADR 0004)

INVALIDAM = ["negativo", "zero_falso", "pico_isolado", "subcaptacao_mes", "repeticao"]


def vizinhas(est, raio=RAIO_VIZ):
    """{estação: [vizinhas a até `raio` km]}"""
    ids = list(est.index)
    lat, lon = est["lat"].values, est["lon"].values
    d = distancia_km(lat[:, None], lon[:, None], lat[None, :], lon[None, :])
    return {a: [ids[j] for j in np.where((d[i] <= raio) & (d[i] > 0))[0]] for i, a in enumerate(ids)}


def aplicar_qc(H, est):
    """Devolve (flags, valido): `flags` = DataFrame de texto (motivos separados por '|', '' = ok);
    `valido` = H com NaN onde alguma flag invalida."""
    est = est.loc[est.index.intersection(H.columns)]
    viz = vizinhas(est)
    flags = {}
    for st in est.index:
        x = H[st]
        nb = [v for v in viz[st] if v in H.columns]
        V = H[nb] if nb else pd.DataFrame(index=H.index)
        n_ok = V.notna().sum(axis=1)
        med, mx = V.median(axis=1), V.max(axis=1)
        tem2 = n_ok >= 2
        f = pd.DataFrame(False, index=H.index, columns=INVALIDAM + ["sem_vizinhas", "revisar"])
        f["negativo"] = x < 0
        f["zero_falso"] = tem2 & (x < ZERO_MAX) & ((V >= VIZ_CHUVA).sum(axis=1) >= 2) & (med >= VIZ_CHUVA)
        f["pico_isolado"] = tem2 & (((x >= PICO_MIN) & (mx < VIZ_SECA)) |
                                    ((x >= PICO_RELATIVO_MIN) & (mx < x / PICO_RAZAO)))
        # subcaptação mensal: só nas horas em que estação e vizinhas têm dado
        ok = x.notna() & med.notna()
        s_mes = x.where(ok).resample("MS").sum()
        v_mes = med.where(ok).resample("MS").sum()
        ruim = (v_mes >= MES_MIN_VIZ) & (s_mes < RAZAO_MIN * v_mes)
        f["subcaptacao_mes"] = ruim.reindex(H.index, method="ffill").fillna(False).astype(bool) & x.notna()
        # repetição: mesmo valor > 0 por REPET_H horas seguidas
        mudou = x.ne(x.shift()).cumsum()
        tam = x.groupby(mudou).transform("size")
        f["repeticao"] = (x > 0) & (tam >= REPET_H) & (med < VIZ_SECA / 10)   # vizinhas secas: pingando, não garoa
        f["sem_vizinhas"] = x.notna() & ~tem2
        f["revisar"] = (x >= REVISAR_MIN) & ~f[INVALIDAM].any(axis=1)
        texto = pd.Series("", index=H.index)
        for c in f.columns:
            texto = texto.where(~f[c], texto + "|" + c)
        flags[st] = texto.str.lstrip("|")
    flags = pd.DataFrame(flags)
    invalida = flags.apply(lambda s: s.str.contains("|".join(INVALIDAM), regex=True))
    return flags, H.where(~invalida)


def teste_eventos_conhecidos(flags, estacoes_boas, janelas=(("2022-02-15 19:00", "2022-02-16 00:00"),
                                                          ("2022-03-20 17:00", "2022-03-21 02:00"))):
    """Regra 3 do ADR 0006: nenhuma flag que invalida nas estações que mediram bem os eventos de 2022."""
    problemas = []
    for ini, fim in janelas:
        sub = flags.loc[ini:fim, [e for e in estacoes_boas if e in flags.columns]]
        for st in sub.columns:
            ruins = sub[st][sub[st].str.contains("|".join(INVALIDAM), regex=True)]
            problemas += [(ini[:10], st, t, m) for t, m in ruins.items()]
    return pd.DataFrame(problemas, columns=["evento", "estacao", "hora", "flags"])


# ---------------------------------------------------------------- QC de 15 min (ADR 0014, D3)
LIMITE_15 = 60.0        # mm/15 min: acima disso é invalidado (maior valor confirmado em 2022: ~49 mm)
PICO_15 = 15.0          # mm/15 min
VIZ_SECA_60 = 2.0       # mm nas vizinhas na hora em torno do bloco
HERDADA, LIMITE, PICO = 1, 2, 4   # bits da máscara de flags


def qc_15min(Q, est, flags_horarios):
    """Duas camadas (ADR 0014):
    1. herdada — a hora (rótulo = fim) foi invalidada pelo QC horário → os 4 blocos dela também;
    2. novas, para o que a tabela horária não vê (ex.: hora com bloco faltando fica NaN e escapa do QC horário):
       - limite: bloco > LIMITE_15 mm;
       - pico: bloco >= PICO_15 mm enquanto as vizinhas (>= 2 com dado) somam < VIZ_SECA_60 mm
         na hora em torno dele (de t-30 a t+15 min) — a regra "pico isolado" do QC horário em 15 min.
    Devolve (bits, valido): `bits` = int8 por célula (soma de HERDADA/LIMITE/PICO, 0 = ok);
    `valido` = Q com NaN onde bits != 0."""
    inv = flags_horarios.apply(lambda s: s.str.contains("|".join(INVALIDAM), regex=True))
    herd = inv.reindex(Q.index.ceil("1h")).reindex(columns=Q.columns).fillna(False).astype(bool)
    herd.index = Q.index
    bits = herd.astype("int8") * HERDADA
    bits += (Q > LIMITE_15).astype("int8") * LIMITE
    # soma das vizinhas na hora em torno do bloco: janela de 4 blocos terminando em t+15 min
    hora = Q.rolling(4, min_periods=1).sum().shift(-1)
    viz = vizinhas(est.loc[est.index.intersection(Q.columns)])
    for st in Q.columns:
        nb = [v for v in viz.get(st, []) if v in Q.columns]
        if len(nb) < 2:
            continue
        V = hora[nb]
        isolado = (V.notna().sum(axis=1) >= 2) & (V.max(axis=1) < VIZ_SECA_60) & (Q[st] >= PICO_15)
        bits[st] += isolado.astype("int8") * PICO
    return bits, Q.where(bits == 0)
