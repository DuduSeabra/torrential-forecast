"""Estações automáticas do INMET (horárias) a partir dos zips anuais de portal.inmet.gov.br/dadoshistoricos.
ADR 0010 / pesquisa 007: vento e umidade abaixo da serra como precursores.

Os zips trazem um CSV por estação (latin-1, ';', vírgula decimal, -9999 = faltante, 8 linhas de cabeçalho).
O formato da data mudou em 2019 ('2011-01-01' + '00:00' → '2026/01/01' + '0000 UTC') e os nomes das colunas
variam entre anos; por isso as colunas são lidas pela POSIÇÃO, que é a mesma em todos os anos.
"""
from io import BytesIO
from pathlib import Path
import re
import zipfile

import numpy as np
import pandas as pd

ESTACOES = ["A603", "A610", "A652", "A621", "A627", "A618"]   # ADR 0010

# posição da coluna no CSV -> nome no projeto
COLUNAS = {2: "chuva_mm", 3: "pressao_hPa", 7: "temp_C", 8: "orvalho_C", 15: "umidade_pct",
           16: "vento_dir", 17: "rajada_ms", 18: "vento_ms"}


def ler_zip_ano(caminho_zip, estacoes=ESTACOES):
    """Lê as estações pedidas de um zip anual. Devolve DataFrame longo (estacao, time UTC, variáveis)."""
    partes = []
    with zipfile.ZipFile(caminho_zip) as z:
        for nome in z.namelist():
            m = re.search(r"_(A\d{3})_", nome)
            if not m or m.group(1) not in estacoes:
                continue
            bruto = z.read(nome).decode("latin-1")
            df = pd.read_csv(BytesIO(bruto.encode("utf-8")), sep=";", skiprows=8, header=0,
                             decimal=",", na_values=["-9999", "-9999,0"], dtype=str)
            data = df.iloc[:, 0].str.replace("/", "-")
            hora = df.iloc[:, 1].str.replace(" UTC", "").str.replace(":", "").str.zfill(4)
            out = pd.DataFrame({"estacao": m.group(1),
                                "time": pd.to_datetime(data + " " + hora, format="%Y-%m-%d %H%M", errors="coerce")})
            for pos, col in COLUNAS.items():
                out[col] = pd.to_numeric(df.iloc[:, pos].str.replace(",", "."), errors="coerce")
            partes.append(out.dropna(subset=["time"]))
    return pd.concat(partes, ignore_index=True) if partes else pd.DataFrame()


def converter_inmet(pasta, saida_parquet, estacoes=ESTACOES):
    """Lê todos os zips anuais da pasta e grava um parquet único. Valores fisicamente impossíveis viram NaN."""
    d = pd.concat([ler_zip_ano(z, estacoes) for z in sorted(Path(pasta).glob("*.zip"))], ignore_index=True)
    d.loc[~d["umidade_pct"].between(1, 100), "umidade_pct"] = np.nan
    d.loc[~d["vento_dir"].between(0, 360), "vento_dir"] = np.nan
    d.loc[d["vento_ms"] < 0, "vento_ms"] = np.nan
    d = d.drop_duplicates(["estacao", "time"]).sort_values(["estacao", "time"]).reset_index(drop=True)
    # componente de sul do vento (m/s): > 0 = vento soprando DE SUL (do mar para a serra)
    d["v_sul_ms"] = -d["vento_ms"] * np.cos(np.radians(d["vento_dir"]))
    d.to_parquet(saida_parquet, index=False)
    return d
