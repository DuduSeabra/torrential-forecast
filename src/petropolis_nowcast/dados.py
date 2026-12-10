"""Carga das redes de pluviômetros de Petrópolis num formato comum.

Formato longo de saída (uma linha por registro):
    station, rede, time (UTC), rain_mm

Redes (ADR 0005 e 0007):
- "cemaden"     — pluviômetros CEMADEN (PED), registro irregular: 10 min com chuva, ~1 h sem chuva.
- "cemaden_geo" — estações geotécnicas CEMADEN (PED), mesmo formato, desde nov/2021.
- "inea"        — rede telemétrica do INEA (Google Drive público), grade regular de 15 min.

Convenção adotada (a verificar no notebook 02): o valor de cada registro é a chuva acumulada
no intervalo que TERMINA no horário do registro.
"""
from pathlib import Path
import re

import numpy as np
import pandas as pd

SENSOR_CHUVA = 10  # CEMADEN: sensor 10 = chuva (mm) no intervalo (notebook 01, seção 3)
LIMITE_LACUNA = pd.Timedelta("2h")  # CEMADEN: >2 h sem registro = estação fora do ar (notebook 01)


# ---------------------------------------------------------------- CEMADEN (pluviométrica e geotécnica)
def carregar_cemaden(pasta, rede="cemaden"):
    """Lê os CSVs do PED e devolve (registros, estações). Só o sensor de chuva.
    Duplicatas (mesma estação e horário) são removidas, mantendo a primeira."""
    cols = ["codestacao", "nome", "latitude", "longitude", "datahora", "id_sensor", "valor"]
    partes = []
    for p in sorted(Path(pasta).glob("*.csv")):
        df = pd.read_csv(p, usecols=cols, parse_dates=["datahora"])
        partes.append(df[df["id_sensor"] == SENSOR_CHUVA])
    df = pd.concat(partes, ignore_index=True).rename(columns={
        "codestacao": "station", "datahora": "time", "valor": "rain_mm",
        "latitude": "lat", "longitude": "lon"})
    estacoes = df.groupby("station")[["nome", "lat", "lon"]].first().assign(rede=rede)
    df = (df[["station", "time", "rain_mm"]]
          .drop_duplicates(["station", "time"])
          .sort_values(["station", "time"])
          .assign(rede=rede).reset_index(drop=True))
    return df, estacoes


# ---------------------------------------------------------------- INEA
# Coordenadas das fichas descritivas do INEA (pasta "Informações Estações").
# Raiz da Serra: a ficha traz longitude 42°04' (erro) — coordenada corrigida em INEA_COORD_ANA.
# "Cel Veiga.xlsx" é cópia de "Coronel Veiga.xlsx"; "Cidade Nova" só tem 6 meses de 2014.
INEA_DMS = {
    "Alto da serra":       ("22°30'49.7\"", "43°10'30.0\""),
    "Barao do Rio Branco": ("22°29'17.4\"", "43°10'39.6\""),
    "Bingen":              ("22°30'33.6\"", "43°11'44.8\""),
    "Centro":              ("22°30'44.2\"", "43°10'47.9\""),
    "Coronel Veiga":       ("22°31'33.9\"", "43°11'37.1\""),
    "Corrêas-Igreja":      ("22°26'36.3\"", "43°08'29.2\""),
    "Cuiabá":              ("22°22'10.7\"", "43°04'06.6\""),
    "Independência":       ("22°32'54.4\"", "43°12'33.4\""),
    "Itaipava":            ("22°24'21.2\"", "43°06'09.1\""),
    "Itamarati":           ("22°29'05.9\"", "43°09'00.9\""),
    "LNCC":                ("22°31'47.7\"", "43°13'01.5\""),
    "Morin":               ("22°31'35.8\"", "43°09'39.3\""),
    "Nogueira":            ("22°25'47.1\"", "43°08'05.7\""),
    "Posse":               ("22°15'29.2\"", "43°04'34.9\""),
    "Quitandinha":         ("22°31'45.6\"", "43°13'25.0\""),
    "Samambaia":           ("22°27'36.4\"", "43°08'27.7\""),
}


# Estações com coordenada errada na ficha do INEA: usa o inventário oficial da ANA (HidroInventario),
# conferido contra a ficha do Alto da Serra (diferença ~200 m). Graus decimais.
INEA_COORD_ANA = {
    "Raiz da Serra": (-22.5767, -43.1869),   # código ANA 2243295, Magé, pé da serra (ficha dizia 42°04'W)
}


def dms_para_graus(txt):
    """'22°30'49.7"' (Sul/Oeste) -> -22.5138"""
    g, m, s = (float(x) for x in re.findall(r"[\d.]+", txt)[:3])
    return -(g + m / 60 + s / 3600)


def _achar(cols, pred):
    return next((c for c in cols if isinstance(c, str) and pred(c.upper().strip())), None)


def converter_inea(pasta_xlsx, saida_parquet):
    """Lê as planilhas do INEA (uma aba por ano; dois formatos de cabeçalho: até 2019 e a partir
    de 2020) e grava um parquet longo. Lento (~5 min) — rodar uma vez só.

    rain_mm = "chuva corrigida" pelo INEA quando a aba tem essa coluna preenchida; senão, a bruta.
    (Não completamos a corrigida com a bruta: onde o INEA apagou um pico espúrio, a corrigida fica vazia.)
    """
    partes = []
    for path in sorted(Path(pasta_xlsx).glob("*.xlsx")):
        est = path.stem
        if est not in INEA_DMS and est not in INEA_COORD_ANA:
            continue
        for aba, raw in pd.read_excel(path, sheet_name=None, header=None).items():
            hdr = next((i for i in range(min(5, len(raw)))
                        if any(isinstance(v, str) and v.upper().strip().startswith("DATA")
                               for v in raw.iloc[i])), None)
            if hdr is None:  # aba sem cabeçalho (ex.: Quitandinha/2018) — ignorada
                continue
            df = raw.iloc[hdr + 1:].copy()
            df.columns = raw.iloc[hdr].tolist()
            cols = list(df.columns)
            c_time = _achar(cols, lambda s: s.startswith("DATA"))
            c_raw = _achar(cols, lambda s: s.startswith("CHUVA") and "CORRIG" not in s and "COLET" not in s)
            c_cor = _achar(cols, lambda s: ("CORRIG" in s or "CORREÇÃO" in s) and "CHUVA" in s)
            c_com = _achar(cols, lambda s: s.startswith("COMENT") and "CHUVA" in s)
            bruta = pd.to_numeric(df[c_raw], errors="coerce").astype("float64")
            corrig = (pd.to_numeric(df[c_cor], errors="coerce").astype("float64")
                      if c_cor else pd.Series(np.nan, index=df.index))
            usa_corrig = corrig.notna().any()
            partes.append(pd.DataFrame({
                "station": est, "time": pd.to_datetime(df[c_time], errors="coerce"),
                "rain_bruta": bruta, "rain_corrig": corrig,
                "rain_mm": corrig if usa_corrig else bruta,
                "comentario": df[c_com].astype("string") if c_com else pd.NA,
            }))
    d = pd.concat(partes, ignore_index=True).dropna(subset=["time"])
    d["comentario"] = d["comentario"].astype("string")
    d.to_parquet(saida_parquet, index=False)
    return d


INEA_FIM_HORA_LOCAL = pd.Timestamp("2015-01-01")  # guia do INEA: horário local até 2014, UTC a partir de 2015


def inea_para_utc(t):
    """Converte para UTC os horários do INEA anteriores a 2015, que estão em horário local
    (America/Sao_Paulo, com horário de verão). Confirmado no notebook 02, seção 4 (defasagem de
    +2 h em 2014). Na volta do horário de verão a hora 23h se repete; esses instantes ambíguos
    viram NaT e são descartados."""
    t = t.copy()
    antigos = t < INEA_FIM_HORA_LOCAL
    t[antigos] = (t[antigos].dt.tz_localize("America/Sao_Paulo", ambiguous="NaT", nonexistent="NaT")
                  .dt.tz_convert("UTC").dt.tz_localize(None))
    return t


def carregar_inea(parquet):
    """Lê o parquet gerado por converter_inea e devolve (registros, estações), com tempo em UTC."""
    d = pd.read_parquet(parquet, columns=["station", "time", "rain_mm"])
    d["time"] = inea_para_utc(d["time"])
    d = d.dropna(subset=["time"]).drop_duplicates(["station", "time"]).sort_values(["station", "time"])
    coords = {k: (dms_para_graus(la), dms_para_graus(lo)) for k, (la, lo) in INEA_DMS.items()}
    coords.update(INEA_COORD_ANA)
    estacoes = pd.DataFrame([(k, k, la, lo) for k, (la, lo) in coords.items()],
                            columns=["station", "nome", "lat", "lon"]).set_index("station").assign(rede="inea")
    estacoes = estacoes[estacoes.index.isin(d["station"].unique())]
    return d.assign(rede="inea").reset_index(drop=True), estacoes


# ---------------------------------------------------------------- agregação para grade comum
INTERVALO_CEMADEN = pd.Timedelta("10min")  # cada registro com chuva vale para os 10 min que terminam nele (notebook 11)


def repartir_cemaden(s, freq):
    """Distribui cada registro do CEMADEN (série indexada pelo horário) entre os blocos de `freq`
    (rótulo = fim do bloco), em proporção ao tempo: o registro de :20 cobre :10–:20, então
    metade vai para o bloco que termina em :15 e metade para o que termina em :30 (ADR 0014)."""
    passo = pd.Timedelta(freq)
    fim = s.index.ceil(freq)
    dentro = np.minimum((s.index - (fim - passo)) / INTERVALO_CEMADEN, 1.0)
    partes = pd.concat([pd.Series(s.values * dentro, index=fim),
                        pd.Series(s.values * (1 - dentro), index=fim - passo)])
    return partes.groupby(level=0).sum()


def agregar(df, freq="1h"):
    """Soma a chuva em blocos regulares (rótulo = fim do bloco). Devolve uma tabela larga
    (linhas = tempo, colunas = estação). Bloco sem dado confiável = NaN:
    - CEMADEN: bloco que cai dentro de uma lacuna (> LIMITE_LACUNA sem registro);
    - INEA: bloco com algum valor de 15 min faltando.
    Blocos menores que 1 h: os registros de 10 min do CEMADEN são repartidos (`repartir_cemaden`).
    """
    sub_horario = pd.Timedelta(freq) < pd.Timedelta("1h")
    largas = {}
    for st, g in df.groupby("station"):
        s = g.set_index("time")["rain_mm"]
        if sub_horario and g["rede"].iloc[0] != "inea":
            s = repartir_cemaden(s, freq)
        soma = s.resample(freq, label="right", closed="right").sum(min_count=1)
        if g["rede"].iloc[0] == "inea":
            esperado = pd.Timedelta(freq) / pd.Timedelta("15min")
            n_ok = s.notna().resample(freq, label="right", closed="right").sum()
            soma[n_ok < esperado] = np.nan
        else:
            # registros sem chuva vêm de hora em hora: bloco vazio fora de lacuna = 0 mm
            soma = soma.fillna(0.0)
            t = g["time"].reset_index(drop=True)
            dt = t.diff()
            for fim, d in zip(t[dt > LIMITE_LACUNA], dt[dt > LIMITE_LACUNA]):
                soma[(soma.index > fim - d + pd.Timedelta(freq)) & (soma.index < fim)] = np.nan
        largas[st] = soma
    return pd.DataFrame(largas)


def distancia_km(lat1, lon1, lat2, lon2):
    """Distância em km (haversine)."""
    lat1, lon1, lat2, lon2 = map(np.radians, (lat1, lon1, lat2, lon2))
    a = np.sin((lat2 - lat1) / 2) ** 2 + np.cos(lat1) * np.cos(lat2) * np.sin((lon2 - lon1) / 2) ** 2
    return 6371 * 2 * np.arcsin(np.sqrt(a))
