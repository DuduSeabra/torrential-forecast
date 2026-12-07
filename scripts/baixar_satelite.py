"""Download em lote dos recortes de satélite para Petrópolis — ADR 0013 (pesquisa 010, D4).

Para cada dia de nov–mar no período pedido, guarda em data/interim/goes/:
    c13/AAAA-MM-DD.nc       recorte ~200 x 200 km da banda 13 (temperatura do topo, K), todas as imagens do dia
    glm/AAAA-MM-DD.parquet  relâmpagos do GLM no mesmo recorte (time, lat, lon, energia, area_km2, qualidade)
Dias já baixados são pulados: dá para interromper (Ctrl+C) e rodar de novo, que ele continua de onde parou.
Os arquivos inteiros do satélite nunca vão para o disco (só os pedaços do recorte).

Uso, a partir da raiz do projeto:
    uv run python scripts/baixar_satelite.py 2017-11-01 2021-03-31 [c13|glm|ambos]
"""
import sys
import time
import traceback
from pathlib import Path

import pandas as pd

from petropolis_nowcast import satelite as sat

VERAO = (11, 12, 1, 2, 3)
PASTA = Path("data/interim/goes")


def dias(inicio, fim):
    d = pd.date_range(inicio, fim, freq="D")
    return d[d.month.isin(VERAO)]


def um_dia(dia, oque):
    fim = dia + pd.Timedelta("1D")
    feito = []
    if oque in ("c13", "ambos"):
        arq = PASTA / "c13" / f"{dia:%Y-%m-%d}.nc"
        if not arq.exists():
            da = sat.serie_abi("ABI-L2-CMIPF", dia, fim, filtro="C13_", cache=arq)
            feito.append(f"c13 {0 if da is None else da.sizes['time']} imagens")
    if oque in ("glm", "ambos") and dia >= pd.Timestamp("2018-02-13"):   # GLM só existe desde 13/02/2018
        arq = PASTA / "glm" / f"{dia:%Y-%m-%d}.parquet"
        if not arq.exists():
            r = sat.raios_glm(dia, fim, cache=arq)
            feito.append(f"glm {len(r)} flashes")
    return feito


def main():
    inicio, fim = pd.Timestamp(sys.argv[1]), pd.Timestamp(sys.argv[2])
    oque = sys.argv[3] if len(sys.argv) > 3 else "ambos"
    lista = dias(inicio, fim)
    print(f"{len(lista)} dias de nov–mar entre {inicio:%Y-%m-%d} e {fim:%Y-%m-%d} ({oque})", flush=True)
    for i, dia in enumerate(lista, 1):
        t0 = time.time()
        try:
            feito = um_dia(dia, oque)
            if feito:
                print(f"[{i}/{len(lista)}] {dia:%Y-%m-%d}: {', '.join(feito)} ({time.time() - t0:.0f} s)", flush=True)
        except Exception:   # um dia problemático não derruba o lote; fica registrado e é tentado de novo na próxima rodada
            print(f"[{i}/{len(lista)}] {dia:%Y-%m-%d}: ERRO\n{traceback.format_exc()}", flush=True)


if __name__ == "__main__":
    main()
