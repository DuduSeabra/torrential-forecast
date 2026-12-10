"""Variáveis de chuva em 15 min para a escada de baselines (ADR 0014, D5).

Regra de ouro: a linha do instante de emissão t (fim do bloco) só usa blocos com rótulo <= t.
Entrada: tabela de 15 min já com QC (`chuva_15min_qc.parquet`), colunas = estações.
Todas as chuvas entram em log (log1p): a distribuição é muito assimétrica.
"""
import numpy as np
import pandas as pd

CHUVA_15 = ["sul_15", "sul_30", "sul_60", "sul_max3h", "subida_30", "raiz_60", "raiz_3h"]


def acumulado(V, blocos):
    """Soma móvel de `blocos` blocos de 15 min por estação (NaN se algum bloco faltar)."""
    return V.rolling(blocos, min_periods=blocos).sum()


def montar_15min(V, sul, raiz="Raiz da Serra"):
    """Tabela de variáveis indexada pelo instante de emissão t.
    - sul_15 / sul_30 / sul_60: maior acumulado entre as estações do sul nos últimos 15, 30 e 60 min;
    - sul_max3h: maior valor de sul_60 nas últimas 3 h (a chuva forte já passou por aqui hoje?);
    - subida_30: sul_60 agora − sul_60 30 min atrás (a chuva está crescendo?), em mm, sem log;
    - raiz_60 / raiz_3h: Raiz da Serra (precursor a montante, ADR 0010) em 60 min e 3 h."""
    S = V[sul]
    m60 = acumulado(S, 4).max(axis=1)
    X = pd.DataFrame(index=V.index)
    X["sul_15"] = np.log1p(S.max(axis=1))
    X["sul_30"] = np.log1p(acumulado(S, 2).max(axis=1))
    X["sul_60"] = np.log1p(m60)
    X["sul_max3h"] = np.log1p(m60.rolling(12, min_periods=1).max())
    X["subida_30"] = m60 - m60.shift(2)
    r = V[raiz]
    X["raiz_60"] = np.log1p(acumulado(r.to_frame(), 4)[raiz])
    X["raiz_3h"] = np.log1p(acumulado(r.to_frame(), 12)[raiz])
    return X
