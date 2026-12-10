"""Catálogo de episódios torrenciais no sul (ADR 0008/0009) e horários de controle para comparação (ADR 0010)."""
import numpy as np
import pandas as pd


def catalogo_sul(H, limiar=40, confirma=20, separacao="6h", inicio_mm=10, janela_inicio="6h"):
    """Episódios torrenciais a partir da tabela horária H (colunas = estações do sul, rótulo = fim da hora, UTC).

    Hora torrencial: alguma estação >= `limiar` mm/h E pelo menos outra >= `confirma` mm/h
    (confirmação por vizinha — evita pico espúrio de um pluviômetro só). Horas a menos de `separacao`
    uma da outra = mesmo episódio. `inicio` = primeira hora com >= `inicio_mm` em alguma estação,
    até `janela_inicio` antes do pico (rótulo de fim da hora; a chuva forte começa 1 h antes do rótulo).
    `primeiro` = primeiro instante torrencial do episódio. Com a tabela de janela móvel de 60 min em 15 min
    (ADR 0014), é o início do evento para medir antecedência. Serve para qualquer frequência de H.
    """
    mx, n_conf = H.max(axis=1), (H >= confirma).sum(axis=1)
    tor = mx[(mx >= limiar) & (n_conf >= 2)]
    grupo = (tor.index.to_series().diff() > pd.Timedelta(separacao)).cumsum()
    linhas = []
    for _, g in tor.groupby(grupo.values):
        pico = g.idxmax()
        jan = mx[pico - pd.Timedelta(janela_inicio):pico]
        linhas.append({"inicio": jan[jan >= inicio_mm].index.min(), "primeiro": g.index.min(), "pico": pico,
                       "max_mm_h": g.max(), "n_estacoes_20": int(n_conf[pico])})
    return pd.DataFrame(linhas)


def controles(H, episodios, por_episodio=5, meses=(11, 12, 1, 2, 3), folga="6h", max_mm=2, seed=0):
    """Horários de controle: mesma hora do dia (UTC) de cada episódio, em outro dia de nov–mar, sem chuva
    relevante no sul (máx < `max_mm` mm/h) num intervalo de ± `folga`. Comparar na mesma hora do dia evita
    confundir "precursor" com o ciclo diário (a hora NÃO entra no modelo — ADR 0009 — só no desenho do teste)."""
    rng = np.random.default_rng(seed)
    mx = H.max(axis=1)
    seco = (mx.rolling(2 * int(pd.Timedelta(folga) / pd.Timedelta("1h")) + 1, center=True).max() < max_mm)
    candidatos = seco[seco & seco.index.month.isin(meses)].index
    datas_ep = set(episodios["inicio"].dt.date)
    escolhidos = []
    for t in episodios["inicio"]:
        mesma_hora = candidatos[(candidatos.hour == t.hour) & ~pd.Index(candidatos.date).isin(datas_ep)]
        if len(mesma_hora):
            escolhidos += list(rng.choice(mesma_hora, size=min(por_episodio, len(mesma_hora)), replace=False))
    return pd.DatetimeIndex(sorted(set(escolhidos)))


def auc(positivos, negativos):
    """Área sob a curva ROC de um precursor isolado (0,5 = não separa; 1 = separa perfeitamente;
    < 0,5 = separa no sentido contrário). Via estatística de Mann-Whitney."""
    p, n = pd.Series(positivos).dropna(), pd.Series(negativos).dropna()
    if len(p) < 5 or len(n) < 5:
        return np.nan
    r = pd.concat([p, n]).rank()
    return (r.iloc[:len(p)].sum() - len(p) * (len(p) + 1) / 2) / (len(p) * len(n))
