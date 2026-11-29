# 0009 — Teste de satélite nos eventos de 2022: banda 13 + GLM (+ RRQPE)

Data: 2026-11-28 · Status: aceita · Pesquisa: [006](../research/006-satelite-goes-glm.md) (Opção A)

## Pergunta que o teste responde
**Quanto tempo antes do início da chuva o satélite mostra que uma tempestade está se formando sobre a cidade?**

**Critério de utilidade (definido pelo usuário):** se o primeiro sinal aparece **≥ 30 min** antes da chuva,
há tempo de acionar o alarme e iniciar medidas de proteção — vale investir no satélite como entrada do
modelo. Se for bem menor, o satélite pouco acrescenta ao aviso (os pluviômetros e o radar já dão o mesmo).

## Decisão
- **Dados:** GOES-16 Full Disk (10 min), bucket público `noaa-goes16` na AWS:
  - ABI L2 CMIP **banda 13** (10,3 µm, 2 km): temperatura do topo e taxa de resfriamento;
  - **GLM** L2 LCFA: raios (taxa por 5 min, *lightning jump*);
  - ABI L2 **RRQPE**: chuva estimada pelo satélite, só para comparação.
- **Eventos:** 15/02/2022 e 20/03/2022, janela de 12 h (12–24 UTC), recorte ~200×200 km em Petrópolis.
- **Análise:** para as estações do sul (ADR 0008), linha do tempo: início da chuva no pluviômetro ×
  primeiro topo frio / resfriamento rápido (raio 15–20 km, por causa da paralaxe de ~14 km) × primeiro raio.
  Também: havia nuvem profunda e raios sobre Morin e Mosela quando marcaram zero?
- **Código:** `src/petropolis_nowcast/satelite.py` (listar/baixar por período, recortar a região) + notebook 03.

## Opções não escolhidas (por ora)
- **A+ (banda visível 0,5 km):** vê os cúmulos ainda jovens, mas ~485 MB por imagem. Retomar se o teste
  mostrar antecedência perto do limite (ex.: 15–25 min) — o visível pode ganhar esses minutos.
- **B (bandas 8–14):** retomar ao montar as entradas do modelo.
- **C (só produtos prontos):** perde o diagnóstico.
