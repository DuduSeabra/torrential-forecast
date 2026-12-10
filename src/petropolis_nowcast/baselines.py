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


# ---------- degrau 5: LightGBM (ADR 0012) ----------
# direção física esperada (+1 = mais → mais chance; -1 = mais → menos chance; 0 = livre)
MONOTONIA = {"sul_1h": 1, "sul_max3h": 1, "raiz_1h": 1, "raiz_3h": 1, "K": 1, "TT": 1, "PW_mm": 1,
             "pressao_anom_copa": -1, "v_sul_anom_copa_3h": 1, "umid_anom_xerem": 0, "umid_anom_vila_militar": 0}

LGBM_BASE = dict(objective="binary", learning_rate=0.03, bagging_fraction=0.8, bagging_freq=1,
                 feature_fraction=0.8, path_smooth=10.0, lambda_l2=1.0, verbose=-1, num_threads=4, seed=0)


def lgbm_prever(X_tr, y_tr, ano_tr, X_va, num_leaves=8, min_data_in_leaf=500, monotonico=False, max_arvores=2000):
    """Treina um LightGBM e devolve P(evento) para X_va (ADR 0012).
    Sem rebalancear classes. Número de árvores escolhido por early stopping no ÚLTIMO ano hidrológico do
    treino (validação interna); depois re-treina em todo o treino com esse número de árvores.
    O ano de validação externa (X_va) nunca participa de nenhuma escolha. Devolve (probabilidades, nº de árvores)."""
    import lightgbm as lgb
    p = dict(LGBM_BASE, num_leaves=num_leaves, min_data_in_leaf=min_data_in_leaf)
    if monotonico:
        p["monotone_constraints"] = [MONOTONIA.get(c, 0) for c in X_tr.columns]
    ano_tr, y_tr = np.asarray(ano_tr), np.asarray(y_tr)
    # último ano do treino com pelo menos 3 horas positivas (um ano sem eventos não serve para early stopping)
    com_eventos = [a for a in np.unique(ano_tr) if y_tr[ano_tr == a].sum() >= 3]
    interno = ano_tr == max(com_eventos)
    d_fit = lgb.Dataset(X_tr[~interno], y_tr[~interno])
    d_int = lgb.Dataset(X_tr[interno], y_tr[interno], reference=d_fit)
    m = lgb.train(p, d_fit, max_arvores, valid_sets=[d_int],
                  callbacks=[lgb.early_stopping(100, verbose=False)])
    n = max(m.best_iteration, 20)
    final = lgb.train(p, lgb.Dataset(X_tr, y_tr), n)
    return final.predict(X_va), n


# ---------- satélite como ajuste sobre a logística de referência (ADR 0013) ----------
class LogisticaOffset:
    """Logística com deslocamento fixo ("offset") no logit:  logit P = offset + b + Σ wᵢ·xᵢ.

    O offset é o logit da logística de referência (chuva + ambiente, treinada em 10 anos). Aqui só aprendemos
    b e os pesos das variáveis NOVAS (satélite), usando o período curto em que elas existem: poucos parâmetros
    para poucos dados. Se o satélite não acrescentar nada, os pesos ficam ~0 e voltamos à referência.
    Faltantes → mediana do treino; variáveis padronizadas; penalidade L2 igual à do scikit-learn
    (minimiza C·Σ perda + ½·Σ w², sem penalizar b)."""

    def __init__(self, C=1.0):
        self.C = C

    def _prep(self, X):
        Z = (np.asarray(X, float) - self.media_) / self.desvio_
        return np.where(np.isfinite(Z), Z, 0.0)          # faltante = mediana → depois de padronizar ≈ (mediana−média)/desvio

    def fit(self, X, y, offset):
        from scipy.optimize import minimize
        X = np.asarray(X, float)
        med = np.nanmedian(X, axis=0)
        X = np.where(np.isfinite(X), X, med)
        self.media_, self.desvio_ = X.mean(0), X.std(0) + 1e-9
        Z, y, o = self._prep(X), np.asarray(y, float), np.asarray(offset, float)
        self.mediana_ = med

        def custo(p):
            z = o + p[0] + Z @ p[1:]
            perda = np.sum(np.logaddexp(0, z) - y * z)
            r = 1 / (1 + np.exp(-z)) - y
            grad = np.r_[r.sum(), Z.T @ r] * self.C + np.r_[0, p[1:]]
            return self.C * perda + 0.5 * np.sum(p[1:] ** 2), grad

        res = minimize(custo, np.zeros(Z.shape[1] + 1), jac=True, method="L-BFGS-B")
        self.intercepto_, self.coef_ = res.x[0], res.x[1:]
        return self

    def predict_proba(self, X, offset):
        X = np.asarray(X, float)
        X = np.where(np.isfinite(X), X, self.mediana_)
        z = np.asarray(offset, float) + self.intercepto_ + self._prep(X) @ self.coef_
        return 1 / (1 + np.exp(-z))
