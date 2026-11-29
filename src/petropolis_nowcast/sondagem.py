"""Sondagens do Galeão (radiossonda, 00 e 12 UTC) do arquivo IGRA2 da NOAA — ADR 0010, pesquisa 007.

Download: https://www.ncei.noaa.gov/data/integrated-global-radiosonde-archive/access/data-por/BRM00083746-data.txt.zip
Formato: texto de largura fixa (IGRA2 v2 data format). Cada sondagem = 1 linha de cabeçalho (#...) + 1 linha por nível.

Índices calculados (os mesmos que a Defesa Civil usou no relatório de 15/02/2022):
- K  = (T850 − T500) + Td850 − (T700 − Td700)  → umidade e instabilidade em níveis médios (> 30: favorável a tempestades)
- TT = T850 + Td850 − 2·T500                    → "Total Totals" (> 40–45: favorável)
- PW = água precipitável (mm): toda a umidade da coluna, se condensasse
- vento em 925 e 850 hPa: direção, velocidade e componente de sul (v > 0 = vento SOPRANDO DE SUL para norte,
  isto é, do mar em direção à serra)
"""
import numpy as np
import pandas as pd


def _num(s, escala=1.0):
    s = s.strip()
    if not s or s.startswith("-9999") or s.startswith("-8888"):
        return np.nan
    return float(s) / escala


def ler_igra2(caminho, ano_min=2010):
    """Lê o arquivo IGRA2 e devolve um DataFrame longo: time (UTC), p_hPa, z_m, t_C, td_C, wdir, wspd_ms."""
    linhas, t = [], None
    with open(caminho) as f:
        for ln in f:
            if ln.startswith("#"):
                ano, mes, dia, hora = int(ln[13:17]), int(ln[18:20]), int(ln[21:23]), int(ln[24:26])
                t = pd.Timestamp(ano, mes, dia, hora % 24) if ano >= ano_min and hora != 99 else None
                continue
            if t is None:
                continue
            p = _num(ln[9:15], 100)                       # Pa -> hPa
            if np.isnan(p):
                continue
            temp, dpdp = _num(ln[22:27], 10), _num(ln[34:39], 10)
            linhas.append((t, p, _num(ln[16:21]), temp, temp - dpdp, _num(ln[40:45]), _num(ln[46:51], 10)))
    return pd.DataFrame(linhas, columns=["time", "p_hPa", "z_m", "t_C", "td_C", "wdir", "wspd_ms"])


def _vapor(td_C):
    """pressão de vapor (hPa) a partir do ponto de orvalho (fórmula de Bolton, 1980)"""
    return 6.112 * np.exp(17.67 * td_C / (td_C + 243.5))


def indices(niveis):
    """Um registro por sondagem com K, TT, PW e vento em 925/850 hPa."""
    def por_sondagem(g):
        g = g.drop_duplicates("p_hPa").set_index("p_hPa").sort_index(ascending=False)
        em = lambda p, c: g.at[p, c] if p in g.index else np.nan
        T850, T700, T500 = em(850, "t_C"), em(700, "t_C"), em(500, "t_C")
        Td850, Td700 = em(850, "td_C"), em(700, "td_C")
        # água precipitável: (1/g) ∫ q dp, da superfície até 300 hPa
        u = g[(g.index >= 300) & g["td_C"].notna()]
        if len(u) >= 4:
            e = _vapor(u["td_C"].values)
            q = 0.622 * e / (u.index.values - 0.378 * e)                  # umidade específica (kg/kg)
            pw = np.trapezoid(q, -u.index.values * 100) / 9.81           # kg/m² = mm
        else:
            pw = np.nan
        out = {"K": (T850 - T500) + Td850 - (T700 - Td700), "TT": T850 + Td850 - 2 * T500, "PW_mm": pw}
        for p in (925, 850):
            d, v = em(p, "wdir"), em(p, "wspd_ms")
            out[f"wdir{p}"], out[f"wspd{p}"] = d, v
            out[f"v_sul{p}"] = -v * np.cos(np.radians(d))   # componente de sul (m/s); >0 = vento de sul
        return pd.Series(out)
    return niveis.groupby("time").apply(por_sondagem)
