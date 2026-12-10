"""Variáveis de satélite por hora de emissão t — ADR 0013 (pesquisa 010, D1-A).

Entrada: os recortes diários de data/interim/goes/ (scripts/baixar_satelite.py).
Saída: tabela horária indexada pela hora de emissão t (UTC, mesma convenção de variaveis.py).

Duas áreas:
- LOCAL   : disco de 25 km em torno do centro das estações do sul (1º distrito);
- MONTANTE: setor de 25–75 km para sul/sudoeste (Baixada e Baía de Guanabara), de onde vem o ar (pesquisa 007).

Paralaxe: o GOES vê Petrópolis de lado, então o topo de uma nuvem alta aparece deslocado para longe do satélite
(para leste-sudeste). Para o ABI, as áreas são deslocadas pelo quanto apareceria o topo de uma nuvem de 9 km
(altura fixa, como no ProbSevere). Os raios do GLM já vêm corrigidos: áreas sem deslocamento.

Sem vazamento de futuro:
- ABI: imagem só conta 15 min depois do INÍCIO da varredura (o disco leva 10 min + processamento). Escolha
  conservadora; o atraso operacional não está documentado (pesquisa 010).
- GLM: raio conta a partir do instante em que ocorreu (atraso de segundos).
"""
from pathlib import Path

import numpy as np
import pandas as pd
import xarray as xr

CENTRO_SUL = (-22.521, -43.197)        # média das 23 estações do sul (ADR 0008)
RAIO_LOCAL_KM = 25
MONTANTE = dict(r0=25, r1=75, az0=150, az1=260)   # anel 25–75 km, azimute 150° (SSE) a 260° (W)
ALTURA_PARALAXE_KM = 9.0
ATRASO_ABI = pd.Timedelta("15min")
FRIO_K = 235.0                         # −38 °C: topo de nuvem profunda

# geometria do GOES-East (mesma dos arquivos da NOAA), em km
_A, _B = 6378.137, 6356.75231414
_H = 35786.023 + _A                    # distância do satélite ao centro da Terra
_LON_SAT = np.radians(-75.0)


# ---------------------------------------------------------------- geometria
def posicao_aparente(lat, lon, altura_km=ALTURA_PARALAXE_KM):
    """Onde o satélite "vê" um ponto que está `altura_km` acima de (lat, lon): seguimos a linha de visada
    satélite → topo da nuvem até ela tocar a superfície da Terra (elipsoide)."""
    la, lo = np.radians(lat), np.radians(lon)
    e2 = 1 - (_B / _A) ** 2
    N = _A / np.sqrt(1 - e2 * np.sin(la) ** 2)
    P = np.array([(N + altura_km) * np.cos(la) * np.cos(lo), (N + altura_km) * np.cos(la) * np.sin(lo),
                  (N * (1 - e2) + altura_km) * np.sin(la)])
    S = np.array([_H * np.cos(_LON_SAT), _H * np.sin(_LON_SAT), 0.0])
    d = P - S
    # S + t·d sobre o elipsoide x²/a² + y²/a² + z²/b² = 1 → equação de 2º grau em t; a 1ª raiz é a superfície visível
    w = np.array([1 / _A**2, 1 / _A**2, 1 / _B**2])
    qa, qb, qc = np.sum(w * d * d), 2 * np.sum(w * S * d), np.sum(w * S * S) - 1
    t = (-qb - np.sqrt(qb**2 - 4 * qa * qc)) / (2 * qa)
    X, Y, Z = S + t * d
    return float(np.degrees(np.arctan(Z / (np.hypot(X, Y) * (1 - e2))))), float(np.degrees(np.arctan2(Y, X)))


def _dist_azimute(lat, lon, centro):
    """Distância (km) e azimute (graus, 0 = norte, 90 = leste) a partir do centro — aproximação plana."""
    lat0, lon0 = centro
    dx = (np.asarray(lon) - lon0) * 111.32 * np.cos(np.radians(lat0))
    dy = (np.asarray(lat) - lat0) * 110.57
    return np.hypot(dx, dy), np.degrees(np.arctan2(dx, dy)) % 360


def mascaras(lat, lon, centro):
    d, az = _dist_azimute(lat, lon, centro)
    return {"local": d <= RAIO_LOCAL_KM,
            "mont": (d > MONTANTE["r0"]) & (d <= MONTANTE["r1"]) & (az >= MONTANTE["az0"]) & (az <= MONTANTE["az1"])}


# ---------------------------------------------------------------- ABI banda 13
def estatisticas_abi(da, centro=CENTRO_SUL, altura_km=ALTURA_PARALAXE_KM):
    """Por imagem e por área: mínimo, p10 e fração abaixo de 235 K da temperatura do topo.
    As áreas são deslocadas pela paralaxe de uma nuvem de `altura_km`."""
    m = mascaras(da["lat"].values, da["lon"].values, posicao_aparente(*centro, altura_km))
    out = pd.DataFrame(index=pd.DatetimeIndex(da["time"].values, name="time"))
    for nome, mk in m.items():
        v = da.values[:, mk]                                   # (imagens, pixels da área)
        ok = np.isfinite(v)
        out[f"{nome}_tb_min"] = np.nanmin(np.where(ok, v, np.inf), axis=1)
        out[f"{nome}_tb_p10"] = np.nanpercentile(v, 10, axis=1)
        n_ok = ok.sum(axis=1)
        out[f"{nome}_frac_frio"] = np.where(n_ok > 0, (v < FRIO_K).sum(axis=1) / np.maximum(n_ok, 1), np.nan)
    return out.replace(np.inf, np.nan)


def _queda(s, minutos):
    """Quanto o p10 esfriou (K) em relação à imagem de ~`minutos` antes (positivo = esfriou = nuvem crescendo).
    Funciona com imagens a cada 15 min (até abr/2019) ou 10 min (depois)."""
    alvo = s.index - pd.Timedelta(minutes=minutos)
    ant = s.reindex(alvo, method="nearest", tolerance=pd.Timedelta("6min"))
    return pd.Series(ant.values - s.values, index=s.index)


def horario_abi(est, horas):
    """Variáveis da hora de emissão t a partir das estatísticas por imagem."""
    est = est.sort_index()
    est = est[~est.index.duplicated()]
    disp = est.copy()
    for a in ("local", "mont"):
        for m in (15, 30):
            disp[f"{a}_esfria_{m}min"] = _queda(est[f"{a}_tb_p10"], m)
    disp.index = disp.index + ATRASO_ABI                   # instante em que a imagem fica disponível
    # maior resfriamento dentro da última hora (tendência > valor do momento — pesquisa 010)
    esfria = [c for c in disp.columns if "esfria" in c]
    disp[esfria] = disp[esfria].rolling("60min").max()
    disp.index = disp.index.astype("datetime64[ns]")
    t = pd.DataFrame(index=pd.DatetimeIndex(horas, name="t").astype("datetime64[ns]")).reset_index()
    m = pd.merge_asof(t, disp.rename_axis("t").reset_index(), on="t", direction="backward",
                      tolerance=pd.Timedelta("30min"))      # sem imagem recente = faltante
    return m.set_index("t")


# ---------------------------------------------------------------- GLM
def horario_glm(raios, horas, centro=CENTRO_SUL, dias_com_dado=None):
    """Flashes nos últimos 15 min e nos 15–60 min antes, tendência e área média, por área.
    Horas de dias sem arquivo do GLM ficam faltantes (≠ zero raios)."""
    # dias sem nenhum raio são gravados como tabela vazia sem tipo: garantir números e datas
    r = raios.astype({"lat": float, "lon": float, "area_km2": float, "qualidade": float})
    r = r.assign(time=pd.to_datetime(r["time"]))
    r = r[r["qualidade"] == 0]
    m = mascaras(r["lat"].values, r["lon"].values, centro)
    horas = pd.DatetimeIndex(horas, name="t").as_unit("ns")
    grade = pd.date_range(horas.min() - pd.Timedelta("1h"), horas.max(), freq="5min").as_unit("ns")
    out = pd.DataFrame(index=horas)
    for nome, mk in m.items():
        rr = r[mk]
        b = pd.DatetimeIndex(rr["time"]).ceil("5min").as_unit("ns")    # bloco de 5 min rotulado pelo fim
        n = rr.groupby(b).size().reindex(grade, fill_value=0)
        area = rr.groupby(b)["area_km2"].sum().reindex(grade, fill_value=0)
        n15, n60, a60 = n.rolling(3).sum(), n.rolling(12).sum(), area.rolling(12).sum()
        out[f"{nome}_raios_15min"] = n15.reindex(horas).values
        out[f"{nome}_raios_15a60min"] = (n60 - n15).reindex(horas).values
        # tendência: taxa nos últimos 15 min menos a taxa média (por 15 min) nos 45 min anteriores
        out[f"{nome}_raios_tend"] = out[f"{nome}_raios_15min"] - out[f"{nome}_raios_15a60min"] / 3
        out[f"{nome}_raios_area"] = (a60 / n60.where(n60 > 0)).reindex(horas).values
    if dias_com_dado is not None:
        dd = pd.DatetimeIndex(dias_com_dado)    # a janela (t − 1 h, t] precisa estar toda em dias baixados
        tem = (horas - pd.Timedelta("1h")).normalize().isin(dd) & (horas - pd.Timedelta("1min")).normalize().isin(dd)
        out.loc[~tem] = np.nan
    return out


# ---------------------------------------------------------------- tudo junto
def montar(pasta="data/interim/goes", centro=CENTRO_SUL, altura_km=ALTURA_PARALAXE_KM):
    """Tabela horária com todas as variáveis de satélite, a partir dos recortes já baixados."""
    pasta = Path(pasta)
    arq_abi = sorted((pasta / "c13").glob("*.nc"))
    arq_glm = sorted((pasta / "glm").glob("*.parquet"))
    est = []
    for a in arq_abi:
        with xr.open_dataarray(a) as da:
            est.append(estatisticas_abi(da.load(), centro, altura_km))
    est = pd.concat(est)
    dias_abi = pd.DatetimeIndex([a.stem for a in arq_abi])
    dias_glm = pd.DatetimeIndex([a.stem for a in arq_glm])
    dias = dias_abi.union(dias_glm)
    horas = pd.DatetimeIndex(np.concatenate([pd.date_range(d + pd.Timedelta("1h"), periods=24, freq="h") for d in dias]),
                             name="t")             # rótulo = fim da hora: 01:00 ... 00:00 do dia seguinte
    X = horario_abi(est, horas)
    # horas de dias sem recorte do ABI: faltante
    X.loc[~(horas - pd.Timedelta("1min")).normalize().isin(dias_abi)] = np.nan
    raios = pd.concat([pd.read_parquet(a) for a in arq_glm], ignore_index=True)
    return X.join(horario_glm(raios, horas, centro, dias_glm))
