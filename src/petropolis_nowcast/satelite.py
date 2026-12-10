"""Acesso ao GOES-East (ABI e GLM) no repositório público da NOAA na AWS, recortado para Petrópolis.

Decisão: ADR 0009. Pesquisa: docs/research/006-satelite-goes-glm.md.

- Só o Full Disk ("F") cobre o Brasil (a cada 10 min desde abr/2019).
- GOES-16 era o GOES-East até abr/2025; depois, GOES-19 (mesmo instrumento e posição).
- Os arquivos são lidos direto da nuvem (s3fs, sem login); para o ABI só os blocos do recorte são baixados.
- Horários sempre em UTC.
"""
from pathlib import Path
import io
import re
import time
from concurrent.futures import ThreadPoolExecutor

import h5py
import numpy as np
import pandas as pd
import s3fs
import xarray as xr

TROCA_GOES19 = pd.Timestamp("2025-04-07")
# recorte padrão: ~200 x 200 km em torno de Petrópolis (lat_min, lat_max, lon_min, lon_max)
BBOX_PETROPOLIS = (-23.4, -21.6, -44.2, -42.2)

_fs = s3fs.S3FileSystem(anon=True)


def _ler(chave, tentativas=4):
    """Lê um arquivo inteiro da AWS, tentando de novo se a rede falhar."""
    for i in range(tentativas):
        try:
            with _fs.open(chave, "rb") as f:
                return f.read()
        except Exception:
            if i == tentativas - 1:
                raise
            time.sleep(2 ** i)


def bucket(t):
    return "noaa-goes19" if pd.Timestamp(t) >= TROCA_GOES19 else "noaa-goes16"


def inicio_do_arquivo(chave):
    """'..._s20220461900207_...' -> Timestamp(2022-02-15 19:00:20.7)  (ano, dia do ano, hh mm ss, décimos)"""
    s = re.search(r"_s(\d{13})(\d)", chave)
    return pd.to_datetime(s.group(1), format="%Y%j%H%M%S") + pd.Timedelta(int(s.group(2)) * 100, "ms")


def listar(produto, inicio, fim, filtro=""):
    """Lista os arquivos de um produto (ex.: 'ABI-L2-CMIPF', 'GLM-L2-LCFA', 'ABI-L2-RRQPEF') entre
    inicio e fim. `filtro`: trecho do nome (ex.: 'C13_' para a banda 13). Devolve DataFrame (time, chave)."""
    chaves = []
    for h in pd.date_range(pd.Timestamp(inicio).floor("h"), pd.Timestamp(fim), freq="h"):
        pasta = f"{bucket(h)}/{produto}/{h:%Y}/{h.dayofyear:03d}/{h:%H}/"
        try:
            chaves += [c for c in _fs.ls(pasta) if filtro in c.split("/")[-1]]
        except FileNotFoundError:   # hora sem dados no bucket (satélite em manobra, falha de recepção)
            pass
    if not chaves:
        return pd.DataFrame({"chave": pd.Series(dtype=str), "time": pd.Series(dtype="datetime64[ns]")})
    df = pd.DataFrame({"chave": chaves})
    df["time"] = df["chave"].map(inicio_do_arquivo)
    return df[(df["time"] >= inicio) & (df["time"] < fim)].sort_values("time").reset_index(drop=True)


# ---------------------------------------------------------------- ABI: projeção geoestacionária
# O ABI não usa lat/lon: cada pixel é um ângulo de visada (x, y em radianos) a partir do satélite.
# Fórmulas do GOES-R Product User Guide (vol. 3, seção 4.2.8).
def _proj(ds):
    p = ds["goes_imager_projection"].attrs
    r_eq, r_pol = p["semi_major_axis"], p["semi_minor_axis"]
    H = p["perspective_point_height"] + r_eq
    return r_eq, r_pol, H, np.radians(p["longitude_of_projection_origin"])


def latlon_para_xy(ds, lat, lon):
    r_eq, r_pol, H, lon0 = _proj(ds)
    lat, lon = np.radians(lat), np.radians(lon)
    e2 = (r_eq**2 - r_pol**2) / r_eq**2
    lat_c = np.arctan((r_pol**2 / r_eq**2) * np.tan(lat))
    rc = r_pol / np.sqrt(1 - e2 * np.cos(lat_c) ** 2)
    sx = H - rc * np.cos(lat_c) * np.cos(lon - lon0)
    sy = -rc * np.cos(lat_c) * np.sin(lon - lon0)
    sz = rc * np.sin(lat_c)
    return np.arcsin(-sy / np.sqrt(sx**2 + sy**2 + sz**2)), np.arctan(sz / sx)


def xy_para_latlon(ds, x, y):
    r_eq, r_pol, H, lon0 = _proj(ds)
    x, y = np.meshgrid(x, y)
    a = np.sin(x) ** 2 + np.cos(x) ** 2 * (np.cos(y) ** 2 + (r_eq**2 / r_pol**2) * np.sin(y) ** 2)
    b = -2 * H * np.cos(x) * np.cos(y)
    c = H**2 - r_eq**2
    rs = (-b - np.sqrt(b**2 - 4 * a * c)) / (2 * a)
    sx, sy, sz = rs * np.cos(x) * np.cos(y), -rs * np.sin(x), rs * np.cos(x) * np.sin(y)
    lat = np.degrees(np.arctan((r_eq**2 / r_pol**2) * sz / np.sqrt((H - sx) ** 2 + sy**2)))
    lon = np.degrees(lon0 - np.arctan(sy / (H - sx)))
    return lat, lon


def recorte_abi(chave, variavel="CMI", bbox=BBOX_PETROPOLIS):
    """Abre um arquivo ABI direto da AWS e devolve só o recorte (DataArray com lat/lon e time).
    CMI da banda 13 = temperatura de brilho em K; RRQPE = chuva estimada em mm/h."""
    lat0, lat1, lon0, lon1 = bbox
    with _fs.open(chave, "rb") as f, xr.open_dataset(f, engine="h5netcdf") as ds:
        xs, ys = latlon_para_xy(ds, np.array([lat0, lat0, lat1, lat1]), np.array([lon0, lon1, lon0, lon1]))
        sub = ds[variavel].sel(x=slice(xs.min(), xs.max()), y=slice(ys.max(), ys.min())).load()
        lat, lon = xy_para_latlon(ds, sub["x"].values, sub["y"].values)
    sub = sub.assign_coords(lat=(("y", "x"), lat), lon=(("y", "x"), lon))
    return sub.expand_dims(time=[inicio_do_arquivo(chave)])


def serie_abi(produto, inicio, fim, filtro="", variavel="CMI", bbox=BBOX_PETROPOLIS, cache=None):
    """Recortes de todo o período empilhados no tempo. `cache`: caminho .nc para salvar/reaproveitar."""
    if cache and Path(cache).exists():
        return xr.open_dataarray(cache)
    arqs = listar(produto, inicio, fim, filtro)

    def seguro(c):  # tenta 3 vezes; se o arquivo continuar falhando, fica de fora (vira lacuna no tempo)
        for i in range(3):
            try:
                return recorte_abi(c, variavel, bbox)
            except Exception:
                time.sleep(2 ** i)
        return None

    with ThreadPoolExecutor(16) as ex:  # vários arquivos ao mesmo tempo (a rede é o gargalo)
        recortes = [r for r in ex.map(seguro, arqs["chave"]) if r is not None]
    if not recortes:
        return None
    da = _limpar(xr.concat(recortes, dim="time", coords="minimal", compat="override"))
    if cache:
        Path(cache).parent.mkdir(parents=True, exist_ok=True)
        da.to_netcdf(cache, engine="h5netcdf")
    return da


def _limpar(da):
    """float32, só as coordenadas úteis e SEM a codificação herdada dos arquivos da NOAA (compressão
    + inteiro escalado). Gravar com essa codificação fazia a releitura derrubar o Python (h5py/HDF5)."""
    da = da.drop_vars([c for c in da.coords if c not in ("time", "y", "x", "lat", "lon")])
    da = da.astype("float32").drop_attrs()
    da.encoding = {}
    for c in da.coords:
        da[c].encoding = {}
    return da


# ---------------------------------------------------------------- GLM: raios
def _desempacotar(d):
    """Variável compactada do NetCDF da NOAA: inteiro de 16 bits (às vezes "sem sinal") × escala + deslocamento.
    O valor de preenchimento (_FillValue) vira NaN."""
    a = d.attrs
    bruto = d[:]
    falta = bruto == a["_FillValue"][0] if "_FillValue" in a else np.zeros(bruto.shape, bool)
    if a.get("_Unsigned", b"false") == b"true":
        bruto = bruto.view(np.uint16)
    v = bruto.astype("float64") * float(a.get("scale_factor", [1.0])[0]) + float(a.get("add_offset", [0.0])[0])
    v[falta] = np.nan
    return v


def raios_glm(inicio, fim, bbox=BBOX_PETROPOLIS, cache=None):
    """Relâmpagos (flashes) do GLM dentro do recorte: DataFrame (time, lat, lon, energia).
    Cada arquivo cobre 20 s do disco inteiro (~0,35 MB)."""
    if cache and Path(cache).exists():
        return pd.read_parquet(cache)
    lat0, lat1, lon0, lon1 = bbox

    def um_arquivo(chave):
        # Baixa o arquivo inteiro (~0,3 MB) de uma vez e lê com h5py: abrir com xarray custava ~0,3 s por
        # arquivo (4.320 arquivos/dia), h5py ~1 ms. Por isso desfazemos a compactação à mão (_desempacotar).
        with h5py.File(io.BytesIO(_ler(chave)), "r") as f:
            if f["flash_lat"].shape[0] == 0:
                return None
            lat, lon = f["flash_lat"][:], f["flash_lon"][:]
            dentro = (lat >= lat0) & (lat <= lat1) & (lon >= lon0) & (lon <= lon1)
            if not dentro.any():
                return None
            area = _desempacotar(f["flash_area"])
            if f["flash_area"].attrs["units"] == b"m2":   # até 2019 os arquivos vêm em km², depois em m²
                area = area / 1e6
            dt = f["flash_time_offset_of_first_event"]
            # "seconds since AAAA-MM-DD ..." (nos arquivos do início de 2018: "milliseconds since ...")
            unidade, base = dt.attrs["units"].decode().split(" since ")
            unidade = {"seconds": "s", "milliseconds": "ms"}[unidade]
            df = pd.DataFrame({"time": pd.Timestamp(base) + pd.to_timedelta(_desempacotar(dt), unit=unidade),
                               "lat": lat, "lon": lon,
                               "energia": _desempacotar(f["flash_energy"]),      # J
                               "area_km2": area,
                               "qualidade": _desempacotar(f["flash_quality_flag"])})  # 0 = flash bom
        return df[dentro]

    with ThreadPoolExecutor(32) as ex:
        partes = [d for d in ex.map(um_arquivo, listar("GLM-L2-LCFA", inicio, fim)["chave"]) if d is not None]
    out = (pd.concat(partes, ignore_index=True).sort_values("time").reset_index(drop=True) if partes
           else pd.DataFrame(columns=["time", "lat", "lon", "energia", "area_km2", "qualidade"]))
    if cache:
        Path(cache).parent.mkdir(parents=True, exist_ok=True)
        out.to_parquet(cache, index=False)
    return out


def arquivos_por_hora(produto, dia):
    """Quantos arquivos do produto existem em cada hora do dia (GLM: 180 por hora = funcionando normal).
    Serve para separar "não houve raio" de "o satélite não mandou dado"."""
    out = {}
    for h in pd.date_range(dia, periods=24, freq="h"):
        try:
            out[h] = len(_fs.ls(f"{bucket(h)}/{produto}/{h:%Y}/{h.dayofyear:03d}/{h:%H}/"))
        except FileNotFoundError:
            out[h] = 0
    return pd.Series(out, name="arquivos")
