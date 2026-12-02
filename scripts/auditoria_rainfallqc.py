"""Auditoria do QC do projeto (src/petropolis_nowcast/qc.py) com o RainfallQC (UKCEH) — ADR 0006.
O RainfallQC é GPLv3: NÃO é dependência do projeto. Rodar num ambiente temporário, a partir da raiz:
    uv run --no-project --with rainfallqc --with pyarrow python scripts/auditoria_rainfallqc.py data/interim auditoria.csv
"""
import sys
import numpy as np
import pandas as pd
import polars as pl
from rainfallqc.checks import neighbourhood_checks as nc

I, saida = sys.argv[1], sys.argv[2]
H = pd.read_parquet(f"{I}/chuva_horaria_bruta.parquet")
H = H.where(H >= 0)   # negativos já são flag "negativo" no nosso QC; o RainfallQC os recusa
F = pd.read_parquet(f"{I}/qc_flags_horario.parquet")
est = pd.read_parquet(f"{I}/estacoes.parquet")
INVALIDAM = ["negativo", "zero_falso", "pico_isolado", "subcaptacao_mes", "repeticao"]

# nomes de coluna simples (o RainfallQC trabalha com polars)
cols = {c: f"g{i}" for i, c in enumerate(H.columns)}
inv = {v: k for k, v in cols.items()}
lat, lon = est.loc[H.columns, "lat"].values, est.loc[H.columns, "lon"].values
R = 6371.0
la, lo = np.radians(lat), np.radians(lon)
d = 2 * R * np.arcsin(np.sqrt(np.sin((la[:, None] - la[None]) / 2) ** 2 +
                              np.cos(la[:, None]) * np.cos(la[None]) * np.sin((lo[:, None] - lo[None]) / 2) ** 2))
df = pl.from_pandas(H.rename(columns=cols).reset_index().rename(columns={"index": "time"}))
if "time" not in df.columns:
    df = df.rename({df.columns[0]: "time"})

linhas = []
for i, st in enumerate(H.columns):
    viz = [cols[H.columns[j]] for j in np.where((d[i] <= 6.0) & (d[i] > 0))[0]]
    if len(viz) < 2:
        continue
    alvo = cols[st]
    sub = df.select(["time", alvo] + viz)
    out = {"estacao": st}
    try:
        w = nc.check_wet_neighbours_hourly(sub, alvo, viz, "hourly", wet_threshold=1.0, min_n_neighbours=2, n_neighbours_ignored=1).to_pandas()
        fl = [c for c in w.columns if "flag" in c.lower()][-1]
        w = w.set_index("time")[fl].reindex(H.index)
        rq = w >= 2
        nos = F[st].str.contains("pico_isolado")
        out.update(wet_rqc=int(rq.sum()), wet_nos=int(nos.sum()), wet_ambos=int((rq & nos).sum()),
                   wet_rqc_e_nos_invalido=int((rq & F[st].str.contains("|".join(INVALIDAM))).sum()))
        out["wet_rqc_2022"] = int(rq.loc["2022-02-15 18:00":"2022-02-16 00:00"].sum() + rq.loc["2022-03-20 16:00":"2022-03-21 02:00"].sum())
    except Exception as e:
        out["erro_wet"] = str(e)[:80]
    try:
        m = nc.check_monthly_neighbours(sub, alvo, viz, "hourly", min_n_neighbours=2).to_pandas()
        fl = [c for c in m.columns if "flag" in c.lower()][-1]
        m = m.set_index("time")[fl]
        m.index = pd.to_datetime(m.index)
        seco = set(m[m <= -2].index.to_period("M").unique())
        nos_mes = F[st].str.contains("subcaptacao").groupby(H.index.to_period("M")).any()
        nos_mes = set(nos_mes[nos_mes].index)
        molhado = set(m[m >= 2].index.to_period("M").unique())
        com_dado = set(H[st].dropna().index.to_period("M").unique())
        out.update(meses_com_dado=len(com_dado), mes_rqc_seco=len(seco & com_dado), mes_nos=len(nos_mes),
                   mes_ambos=len(seco & nos_mes), mes_so_rqc=";".join(sorted(str(x) for x in (seco & com_dado) - nos_mes))[:400],
                   mes_rqc_molhado=len(molhado & com_dado))
    except Exception as e:
        out["erro_mes"] = str(e)[:80]
    linhas.append(out)
    print(st, out, flush=True)

pd.DataFrame(linhas).to_csv(saida, index=False)
