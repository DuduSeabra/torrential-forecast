"""Variáveis (features) horárias para os degraus 4–5 da escada de baselines — ADR 0010/0011.

Regra de ouro: a linha da hora de emissão t só usa dados disponíveis ATÉ t (nada do futuro).
- Pluviômetros (rótulo = fim da hora): valor rotulado t já está disponível em t.
- INMET (hora UTC da observação): valor em t disponível em t.
- Sondagem do Galeão (00/12 UTC): só conta 2 h depois do lançamento (o balão leva ~1,5 h para subir
  e o dado ainda precisa ser transmitido). Sondagem com mais de 14 h = faltante.
Variáveis de ambiente medem "o dia está propício?"; as de chuva medem "já começou?".

Ciclo diário (ADR 0009 — a hora do dia NÃO é variável do modelo): umidade, pressão e vento têm um ciclo
diário forte (a umidade cai à tarde, a pressão tem uma "maré" de ~2 hPa, a brisa marítima sopra de sul à
tarde). Usados crus, viram um "relógio disfarçado". Por isso entram como ANOMALIA: valor − média da MESMA
hora do dia nos 30 dias anteriores. A hora só é usada para calcular essa média; o modelo nunca a vê.
"""
import numpy as np
import pandas as pd

ATRASO_SONDAGEM = pd.Timedelta("2h")
VALIDADE_SONDAGEM = pd.Timedelta("14h")

CHUVA = ["sul_1h", "sul_max3h", "raiz_1h", "raiz_3h"]
AMBIENTE = ["K", "TT", "PW_mm", "pressao_anom_copa", "v_sul_anom_copa_3h", "umid_anom_xerem", "umid_anom_vila_militar"]
AMBIENTE_CRU = ["K", "TT", "PW_mm", "pressao_anom30d_copa", "v_sul_copa_3h", "umid_xerem", "umid_vila_militar"]   # versão do 1º teste


def anomalia_diaria(x, dias=30, min_dias=10):
    """x − média da mesma hora do dia (UTC) nos `dias` dias ANTERIORES (só passado: sem vazamento)."""
    media = x.groupby(x.index.hour, group_keys=False).apply(
        lambda s: s.shift(1).rolling(dias, min_periods=min_dias).mean())
    return x - media.reindex(x.index)


def _ultima_sondagem(idx, sond):
    s = sond.copy()
    s.index = s.index + ATRASO_SONDAGEM          # instante em que o dado fica disponível
    s = s.sort_index()
    m = pd.merge_asof(pd.DataFrame(index=idx).rename_axis("t").reset_index(),
                      s.rename_axis("t").reset_index(), on="t", direction="backward",
                      tolerance=VALIDADE_SONDAGEM)
    return m.set_index("t")


def montar(H, sul, sond, inmet):
    """Tabela de variáveis indexada pela hora de emissão t (UTC)."""
    idx = H.index
    X = pd.DataFrame(index=idx)
    R = H[sul].max(axis=1)                       # máximo do sul (sem exigir nº mínimo de estações)
    raiz = H["Raiz da Serra"]
    X["sul_1h"] = np.log1p(R)                    # log: chuva é muito assimétrica (0 quase sempre, às vezes 80)
    X["sul_max3h"] = np.log1p(R.rolling(3, min_periods=1).max())
    X["raiz_1h"] = np.log1p(raiz)
    X["raiz_3h"] = np.log1p(raiz.rolling(3, min_periods=1).sum())

    S = _ultima_sondagem(idx, sond[["K", "TT", "PW_mm"]])
    X[["K", "TT", "PW_mm"]] = S[["K", "TT", "PW_mm"]].values

    def serie(cod, var):
        return inmet[inmet["estacao"] == cod].set_index("time")[var].reindex(idx)

    p, v = serie("A652", "pressao_hPa"), serie("A652", "v_sul_ms")
    u_x, u_v = serie("A603", "umidade_pct"), serie("A621", "umidade_pct")
    # versão crua (1º teste, notebook 07): só tira a sazonalidade da pressão
    X["pressao_anom30d_copa"] = p - p.shift(1).rolling(30 * 24, min_periods=10 * 24).mean()
    X["v_sul_copa_3h"] = v.rolling(3, min_periods=1).mean()
    X["umid_xerem"], X["umid_vila_militar"] = u_x, u_v
    # versão sem ciclo diário (anomalia da mesma hora)
    X["pressao_anom_copa"] = anomalia_diaria(p)
    X["v_sul_anom_copa_3h"] = anomalia_diaria(v).rolling(3, min_periods=1).mean()
    X["umid_anom_xerem"] = anomalia_diaria(u_x)
    X["umid_anom_vila_militar"] = anomalia_diaria(u_v)
    return X
