"""Protocolo de avaliação da Fase 3 — ADR 0011 (pesquisa 008).

Convenções:
- Tabela horária H: rótulo = FIM da hora, em UTC (a hora rotulada 15:00 cobre 14:00–15:00).
- "Emissão" em t = fim da hora t: o modelo só pode usar dados com rótulo <= t.
- Alvo regional, antecedência h: alguma estação do sul terá chuva >= L na hora rotulada t+h.
- Ano hidrológico = jul–jun, identificado pelo ano em que começa (2021 = jul/2021–jun/2022). O corte em julho
  (meio da estação seca) deixa cada estação chuvosa (nov–mar) inteira num único bloco — nenhum verão é partido
  entre treino e validação.
"""
import numpy as np
import pandas as pd

LAT_SUL = -22.47                          # ADR 0008 (aproximação do 1º distrito)
FIM_DADOS = pd.Timestamp("2026-11-21 00:00")   # ADR 0014: depois disso, só no teste pseudo-prospectivo (abr/2027)
INICIO_TESTE = pd.Timestamp("2021-07-01")  # teste = anos hidrológicos 2021/22 em diante (inclui 15/02 e 20/03/2022)
VERAO = (11, 12, 1, 2, 3)                 # estação chuvosa
SEMANAS_VERAO = 151 / 7                   # nov–mar ≈ 21,6 semanas
MIN_ESTACOES = 5                          # alvo só vale se >= 5 estações do sul têm dado na hora


# ---------- divisão no tempo ----------
def estacoes_sul(est, colunas):
    """Estações-alvo do sul (Raiz da Serra fica de fora: é precursor, ADR 0010)."""
    sul = est.index[(est["lat"] < LAT_SUL) & (est.index != "Raiz da Serra")]
    return [c for c in colunas if c in sul]


def ano_hidrologico(idx):
    """Ano de início do ano hidrológico (jul–jun) de cada instante."""
    idx = pd.DatetimeIndex(idx)
    return pd.Index(idx.year - (idx.month < 7), name="ano_hidrologico")


def folds_ano_hidrologico(idx, inicio_teste=INICIO_TESTE):
    """Validação "um ano hidrológico por vez" só no desenvolvimento (antes de `inicio_teste`).
    Gera (ano, máscara_treino, máscara_validação). O período de teste nunca aparece aqui."""
    idx = pd.DatetimeIndex(idx)
    temp = np.asarray(ano_hidrologico(idx))
    dev = np.asarray(idx < inicio_teste)
    for s in np.unique(temp[dev]):
        yield int(s), dev & (temp != s), dev & (temp == s)


# ---------- alvo ----------
def chuva_regional(H_sul, min_estacoes=MIN_ESTACOES):
    """Máximo horário entre as estações do sul (NaN se menos de `min_estacoes` com dado)."""
    return H_sul.max(axis=1).where(H_sul.notna().sum(axis=1) >= min_estacoes)


def alvo_janela(regional, limiar, k, passo="15min"):
    """Alvo em 15 min (ADR 0014): y_k(t) = 1 se a chuva regional em janela móvel de 60 min passar de `limiar`
    em algum instante de (t + (k−1) h, t + k h]. k = 1: "na próxima hora"; k = 2: "entre 1 e 2 h"; etc.
    NaN se a janela tiver menos de 2 instantes com dado."""
    n = int(pd.Timedelta("1h") / pd.Timedelta(passo))
    acima = (regional >= limiar).astype(float).where(regional.notna())
    janela = acima.rolling(n, min_periods=2).max()          # janela que TERMINA em cada instante
    return janela.shift(-n * k)


def alvo(regional, limiar, h):
    """y(t) = 1 se a hora t+h tiver chuva regional >= limiar (índice = hora de emissão t)."""
    obs = (regional >= limiar).astype(float).where(regional.notna())
    return pd.Series(obs.reindex(obs.index + pd.Timedelta(hours=h)).values, index=obs.index)


# ---------- métricas probabilísticas ----------
def brier(p, y):
    p, y = np.asarray(p, float), np.asarray(y, float)
    return np.mean((p - y) ** 2)


def bss(p, y, p_ref):
    """Brier skill score: 0 = igual à referência (climatologia), 1 = perfeito, < 0 = pior."""
    return 1 - brier(p, y) / brier(p_ref, y)


def pr_auc(p, y):
    """Área sob precisão × revocação (average precision). Referência sem habilidade = taxa de eventos."""
    p, y = np.asarray(p, float), np.asarray(y, float)
    ordem = np.argsort(-p, kind="mergesort")
    y = y[ordem]
    acertos = np.cumsum(y)
    precisao = acertos / np.arange(1, len(y) + 1)
    return precisao[y == 1].mean() if y.sum() else np.nan


def confiabilidade(p, y, bordas=(0, .005, .01, .02, .05, .1, .2, .3, .5, 1)):
    """Tabela do diagrama de confiabilidade: prob. média prevista × frequência observada por faixa."""
    d = pd.DataFrame({"p": p, "y": y})
    d["faixa"] = pd.cut(d["p"], bordas, include_lowest=True)
    return d.groupby("faixa", observed=True).agg(p_media=("p", "mean"), freq_obs=("y", "mean"), n=("y", "size"))


# ---------- métricas de alerta (limiar de probabilidade) ----------
def scores_alerta(alerta, y):
    """POD, FAR, CSI, viés de frequência e SEDI a partir de alertas binários."""
    a_, y_ = np.asarray(alerta, bool), np.asarray(y, float) == 1
    a = np.sum(a_ & y_); b = np.sum(a_ & ~y_); c = np.sum(~a_ & y_); d = np.sum(~a_ & ~y_)
    H = a / (a + c) if a + c else np.nan
    F = b / (b + d) if b + d else np.nan
    with np.errstate(divide="ignore", invalid="ignore"):
        sedi = ((np.log(F) - np.log(H) - np.log(1 - F) + np.log(1 - H)) /
                (np.log(F) + np.log(H) + np.log(1 - F) + np.log(1 - H)))
    return {"POD": H, "FAR": b / (a + b) if a + b else np.nan, "CSI": a / (a + b + c) if a + b + c else np.nan,
            "vies": (a + b) / (a + c) if a + c else np.nan, "SEDI": sedi}


def limiar_csi_max(p, y, grade=None):
    """Limiar de probabilidade que maximiza o CSI (ponto provisório para comparar modelos — ADR 0011)."""
    grade = np.unique(np.asarray(p)) if grade is None else grade
    csi = [scores_alerta(np.asarray(p) >= g, y)["CSI"] for g in grade]
    return float(grade[int(np.nanargmax(csi))])


# ---------- avaliação por evento (estilo NWS) ----------
def episodios(regional, limiar, separacao="6h"):
    """Episódios observados: horas >= limiar a menos de `separacao` uma da outra = mesmo episódio."""
    t = regional.index[regional >= limiar]
    if len(t) == 0:
        return pd.DataFrame(columns=["inicio", "fim"])
    g = (t.to_series().diff() > pd.Timedelta(separacao)).cumsum().values
    return pd.DataFrame({"inicio": t.to_series().groupby(g).min().values, "fim": t.to_series().groupby(g).max().values})


def avaliar_eventos(emissoes, eps, janela="3h", separacao="3h", resolucao="1h"):
    """Avaliação por evento de uma série de alertas.

    emissoes : DatetimeIndex com os instantes em que um alerta foi emitido (p >= limiar).
    eps      : episódios observados (`episodios`), com rótulo de fim de hora.
    Episódio AVISADO ANTES: houve alerta entre (início da chuva − `janela`) e o início da chuva.
    Episódio AVISADO TARDE: o primeiro alerta só saiu com a chuva forte já em andamento (útil, mas sem antecedência).
    A chuva forte começa entre `inicio − 1h` e `inicio`; com dado horário só conhecemos a antecedência
    com resolução de 1 h, então reportamos a antecedência MÍNIMA GARANTIDA = (inicio − 1h) − 1º alerta.
    Em 15 min (ADR 0014), `resolucao="15min"`: o limiar foi cruzado entre inicio − 15 min e inicio.
    Alertas seguidos (a menos de `separacao`) contam como UM aviso (≈ um SMS); aviso que não toca nenhuma
    janela de episódio = alarme falso.
    """
    emissoes = pd.DatetimeIndex(emissoes).sort_values()
    J = pd.Timedelta(janela)
    linhas = []
    for _, e in eps.iterrows():
        comeco = e["inicio"] - pd.Timedelta(resolucao)
        a = emissoes[(emissoes >= comeco - J) & (emissoes <= e["fim"])]
        antes = a[a <= comeco]
        linhas.append({"inicio": e["inicio"], "avisado_antes": len(antes) > 0,
                       "avisado_tarde": len(a) > 0 and len(antes) == 0,
                       "antecedencia_min": (comeco - antes[0]) / pd.Timedelta("1min") if len(antes) else 0.0})
    ev = pd.DataFrame(linhas)
    # avisos = grupos de alertas; falso se não cruza nenhuma janela de episódio
    if len(emissoes):
        g = (emissoes.to_series().diff() > pd.Timedelta(separacao)).cumsum().values
        av = emissoes.to_series().groupby(g).agg(["min", "max"])
        jan_ini = (eps["inicio"] - pd.Timedelta(resolucao) - J).values
        jan_fim = eps["fim"].values
        falso = [not np.any((av_max >= jan_ini) & (av_min <= jan_fim)) for av_min, av_max in
                 zip(av["min"].values, av["max"].values)]
        n_avisos, n_falsos = len(av), int(np.sum(falso))
        n_verao = int(pd.DatetimeIndex(av["min"]).month.isin(VERAO).sum())
    else:
        n_avisos = n_falsos = n_verao = 0
    return ev, {"episodios": len(ev),
                "avisados_antes_%": 100 * ev["avisado_antes"].mean() if len(ev) else np.nan,
                "avisados_tarde_%": 100 * ev["avisado_tarde"].mean() if len(ev) else np.nan,
                "antec_>=20min_%": 100 * (ev["antecedencia_min"] >= 20).mean() if len(ev) else np.nan,
                "antec_>=30min_%": 100 * (ev["antecedencia_min"] >= 30).mean() if len(ev) else np.nan,
                "antec_>=40min_%": 100 * (ev["antecedencia_min"] >= 40).mean() if len(ev) else np.nan,
                "antec_mediana_min": ev["antecedencia_min"].median() if len(ev) else np.nan,
                "avisos": n_avisos, "avisos_nov_mar": n_verao, "alarmes_falsos": n_falsos}


# ---------- utilitários para comparar modelos ----------
def validacao_cruzada(y, prever, inicio_teste=INICIO_TESTE):
    """Previsões fora da amostra (OOF) com "um ano hidrológico por vez".
    `prever(m_treino, m_val)` recebe máscaras booleanas (já sem alvo faltante) e devolve as probabilidades
    das linhas de validação."""
    partes = []
    for _, tr, va in folds_ano_hidrologico(y.index, inicio_teste):
        m, v = tr & y.notna().values, va & y.notna().values
        if v.sum():
            partes.append(pd.Series(prever(m, v), index=y.index[v]))
    return pd.concat(partes)


def curva_compromisso(probs, eps, grade, n_anos, resolucao="1h"):
    """Curva avisos × episódios avisados. `probs` = lista de Series OOF (uma por antecedência h);
    o sistema emite alerta se ALGUMA antecedência passar do limiar."""
    pts = []
    for g in grade:
        emis = pd.DatetimeIndex([])
        for p in probs:
            emis = emis.union(p.index[p >= g])
        _, r = avaliar_eventos(emis, eps, resolucao=resolucao)
        pts.append({"limiar": g, "avisados_antes_%": r["avisados_antes_%"], "antec_20min_%": r["antec_>=20min_%"],
                    "antec_40min_%": r["antec_>=40min_%"], "antec_mediana_min": r["antec_mediana_min"],
                    "avisos_ano": r["avisos"] / n_anos,
                    "avisos_semana_verao": r["avisos_nov_mar"] / n_anos / SEMANAS_VERAO,
                    "falsos_ano": r["alarmes_falsos"] / n_anos})
    return pd.DataFrame(pts)


# ---------- incerteza: bootstrap pareado (Gilleland 2020) ----------
def bootstrap_dias(y, pa, pb, metrica, n=1000, semente=0):
    """Diferença metrica(pb) − metrica(pa) reamostrando DIAS inteiros (as horas de um mesmo dia são dependentes).
    Os dois modelos usam os mesmos dias em cada réplica (pareado). Devolve as n diferenças."""
    y, pa, pb = (pd.Series(np.asarray(v, float), index=y.index) for v in (y, pa, pb))
    dia = y.index.normalize()
    grupos = [np.flatnonzero(dia == d) for d in dia.unique()]
    rng = np.random.default_rng(semente)
    difs = []
    for _ in range(n):
        idx = np.concatenate([grupos[i] for i in rng.integers(0, len(grupos), len(grupos))])
        difs.append(metrica(pb.values[idx], y.values[idx]) - metrica(pa.values[idx], y.values[idx]))
    return np.array(difs)


def bootstrap_episodios(a, b, n=1000, semente=0):
    """Diferença na % de episódios que cumprem um critério (ex.: avisado antes), modelo b − modelo a,
    reamostrando episódios. `a` e `b`: vetores booleanos alinhados por episódio."""
    a, b = np.asarray(a, float), np.asarray(b, float)
    rng = np.random.default_rng(semente)
    i = rng.integers(0, len(a), (n, len(a)))
    return 100 * (b[i].mean(1) - a[i].mean(1))
