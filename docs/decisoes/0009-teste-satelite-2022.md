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

## Resultado e decisões seguintes (2026-11-29) — ver notebook 03
- **15/02/2022:** a célula nasceu ~3 km ao sul do Alto da Serra. Antecedência sobre o início da chuva:
  início do crescimento rápido do topo ~30 min (São Sebastião) / ~45 min (Alto da Serra); primeiro raio e
  topo −20 °C ~7–25 min; topo −38 °C junto ou depois da chuva (indício de chuva "quente"/orográfica).
- **20/03/2022:** céu já coberto de nuvens altas; primeiro raio 20–50 min antes (mediana 30).
- **Zeros do CEM Morin e CEM Mosela confirmados como falsos** (topo −66 °C e >1.100 raios em 20 km).
- **RRQPE** subestima ~90% (máx. 6,5–19 mm/h onde os pluviômetros mediram 80–108 mm/h) e atrasa ~30 min.

**Decisões do usuário:**
1. **Critério de antecedência:** **30 min = ideal; 20 min = mínimo aceitável.**
2. **A hora do dia NÃO entra como variável do modelo** — ele precisa generalizar (≈1 em 5 episódios
   torrenciais do sul começa à noite/manhã). A propensão de cada período deve vir de variáveis físicas
   (aquecimento, umidade, instabilidade). Na **avaliação e no monitoramento**, dar ênfase aos períodos mais
   propensos (12h–21h local, nov–mar) — métricas separadas por período, sem descuidar dos noturnos.
3. **Próximos passos aprovados:** (a) pesquisa 007 — influência da Baixada/Raiz da Serra/Rio (vento sul,
   brisa, tempestades que sobem a escarpa) e dados disponíveis; (b) teste de precursores nos 95 episódios;
   (c) banda visível em 15/02 e teste de especificidade com episódios de todos os horários.
