"""Escada de baselines — ADR 0011. Degraus 1–3 são frequências condicionais estimadas no treino:
P(evento | "situação"), em que a situação muda de degrau para degrau.

1. Climatologia           : situação = (mês, hora local da hora-alvo). Única vez em que a hora entra (ADR 0009):
                            como referência, não como modelo.
2. Persistência regional  : situação = faixa da chuva máxima no sul na última hora.
3. Persistência + Raiz    : situação = (faixa no sul, faixa na Raiz da Serra) na última hora.
"""
import numpy as np
import pandas as pd

FAIXAS_MM = [-np.inf, 0.2, 2, 5, 10, 20, 40, np.inf]   # mm na última hora


def frequencia_condicional(chave_treino, y_treino, chave_prever, alpha=20):
    """P(y=1 | chave) com suavização: (eventos + alpha·p_global) / (n + alpha).
    Chaves raras (poucos casos) ficam perto da taxa global em vez de 0 ou 1."""
    d = pd.DataFrame({"k": np.asarray(chave_treino), "y": np.asarray(y_treino, float)}).dropna()
    p0 = d["y"].mean()
    g = d.groupby("k")["y"].agg(["sum", "size"])
    p = (g["sum"] + alpha * p0) / (g["size"] + alpha)
    return pd.Series(np.asarray(chave_prever)).map(p).fillna(p0).values


def chave_climatologia(idx, h):
    """Código mês*100 + hora local da hora-ALVO t+h — America/Sao_Paulo (inclui horário de verão até 2019)."""
    alvo = (pd.DatetimeIndex(idx) + pd.Timedelta(hours=h) - pd.Timedelta("30min"))   # meio da hora-alvo
    local = alvo.tz_localize("UTC").tz_convert("America/Sao_Paulo")
    return np.asarray(local.month * 100 + local.hour)


def faixa(x):
    """Índice da faixa de chuva (-1 = sem dado)."""
    return pd.cut(pd.Series(np.asarray(x, float)), FAIXAS_MM, labels=False).fillna(-1).astype(int).values


def chave_persistencia(regional):
    return faixa(regional)


def chave_persistencia_raiz(regional, raiz):
    """Código faixa_sul*10 + (faixa_raiz + 1)."""
    return faixa(regional) * 10 + faixa(raiz) + 1


def logistica(cols, C=1.0, indicadores=()):
    """Degrau 4 — regressão logística: P = sigmoide(b + Σ wᵢ·xᵢ).
    Faltantes → mediana do TREINO. Por padrão SEM coluna indicadora de "estava faltando": os buracos das
    estações (INEA Raiz da Serra, INMET) coincidem com certos anos, e os indicadores aprendiam esse
    artefato do registro em vez de física (notebook 07). `indicadores` = colunas que ganham indicador.
    Variáveis padronizadas (média 0, desvio 1) para que os pesos sejam comparáveis.
    C = inverso da regularização L2. Sem rebalancear classes: queremos probabilidades calibradas."""
    from sklearn.compose import ColumnTransformer
    from sklearn.impute import SimpleImputer
    from sklearn.linear_model import LogisticRegression
    from sklearn.pipeline import make_pipeline
    from sklearn.preprocessing import StandardScaler
    com = [c for c in cols if c in indicadores]
    sem = [c for c in cols if c not in indicadores]
    prep = ColumnTransformer([("com_ind", SimpleImputer(strategy="median", add_indicator=True), com),
                              ("sem_ind", SimpleImputer(strategy="median"), sem)], verbose_feature_names_out=False)
    return make_pipeline(prep, StandardScaler(), LogisticRegression(C=C, max_iter=2000))
