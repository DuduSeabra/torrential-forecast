# 0008 — Recorte espacial: prever no sul (1º distrito), usar todas as estações como entrada

Data: 2026-11-28 · Status: aceita · Evidência: [notebook 02](../../notebooks/02_eda_tres_redes.ipynb) (seção 6)

## Contexto
Petrópolis é extensa (~35 km de norte a sul) e a chuva é muito localizada: a correlação da chuva
horária entre estações cai de ~0,6–0,9 (< 3 km) para ~0,3 (10 km) e ~0,15 (20–30 km).
O sul (1º distrito, crista da Serra do Mar) tem ~2× mais chuva anual (mediana ~2300 vs ~1100 mm)
e ~5× mais horas ≥40 mm (2,0 vs 0,4 por estação-ano), com pico às 16–18 h local; o evento de
15/02/2022 ficou inteiro no sul.

## Opções consideradas
- **A — Alvo só no sul; todas as estações (e depois satélite) como entrada.** ← escolhida
- B — Um modelo por região.
- C — Um modelo para todas as estações, com a região como feature.
- D — Só dados do sul (entrada e alvo).

## Decisão
- **Alvo:** estações com latitude < −22,47 (`LAT_SUL` no notebook 02; aproximação do 1º distrito),
  das três redes (CEMADEN, CEMADEN-GEO, INEA). Hoje: 23 estações.
- **Entrada:** todas as estações das três redes; satélite entra depois (ADR 0007).
- **Avaliação e baselines:** só nas estações do sul.

## Consequências
- O QC (ADR 0006) prioriza as estações do sul, mas roda em todas (o norte serve de vizinho).
- O norte (inclusive o Vale do Cuiabá de 2011) fica fora do alvo; pode voltar num trabalho futuro.
- O corte por latitude pode ser refinado (ex.: polígono do 1º distrito) sem mudar a decisão.
