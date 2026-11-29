# 006 — Satélite GOES (ABI + GLM): que sinais usar, com que antecedência, e como baixar
Data: 2026-11-28 · Status: decidido (ADR 0009 — Opção A)

## Pergunta
Quais sinais do GOES-16/19 (imagens ABI e raios do GLM) indicam, com antecedência útil (0–3 h), que uma
tempestade vai nascer ou se intensificar sobre Petrópolis — e qual o desenho mínimo (canais, recorte,
download) para testá-los nos eventos de 15/02 e 20/03/2022?

## Por que importa para Petrópolis
- O evento de 15/02/2022 **nasceu sobre a cidade**: a Defesa Civil relata que às 13h30 e 15h20 (local)
  o satélite "não indicava instabilidades significativas" e só o radar do Alerta Rio mostrou os núcleos
  às ~15h20 ([relatório](https://www.petropolis.rj.gov.br/pmp/phocadownload/defesa-civil/relatorios/2025/Relatrio%20-%20%20Eventos%20chuvosos%20de%2015%20de%20fevereiro%20de%202022.pdf), pesquisa 005).
  Alcântara et al. descrevem uma "nuvem orográfica" que, com vento sul perpendicular à serra, virou uma
  célula convectiva que durou horas, e que não foi prevista por modelos numéricos (pesquisa 002).
- Precisamos saber **se** e **quanto antes** o satélite enxergaria esse tipo de evento — e usá-lo como
  testemunha no QC (zeros suspeitos do CEMADEN Morin e Mosela, notebook 02).

### Conceitos rápidos
- **ABI** (*Advanced Baseline Imager*): a câmera do GOES; 16 bandas (2 visíveis, 4 do infravermelho
  próximo, 10 do infravermelho). O infravermelho funciona de dia e de noite.
- **Temperatura de brilho (BT):** o infravermelho mede a temperatura do que o satélite "vê". Sobre uma
  nuvem espessa, é a temperatura do **topo**: quanto mais fria, mais alta (a atmosfera esfria ~6,5 °C/km).
  Topos < ~−40 °C (233 K) indicam nuvem profunda; **resfriamento rápido do topo** = nuvem crescendo.
- **Bandas usadas em iniciação convectiva:** 13 (10,3 µm, "janela limpa": topo da nuvem); 8/9/10
  (6,2/6,9/7,3 µm, vapor d'água em níveis alto/médio/baixo); 11 (8,4 µm) e 14 (11,2 µm), cuja diferença
  com a 13 indica **glaciação** (gotas virando gelo — sinal de nuvem convectiva madura).
- **GLM** (*Geostationary Lightning Mapper*): detecta relâmpagos (nuvem-solo e intranuvem) em todo o disco,
  continuamente, ~8 km. **Lightning jump:** aumento brusco da taxa de raios — sinal de corrente ascendente
  se fortalecendo, que costuma **preceder** granizo, vento forte e chuva intensa.
- **Paralaxe:** o satélite está sobre o equador a 75,2°W; Petrópolis fica a ~32° de longitude e 22,5° de
  latitude disso. *Eu calculo* um ângulo zenital de ~44°: o topo de uma nuvem de 15 km aparece deslocado
  **~14 km** da posição real (para longe do ponto subsatélite). Comparar satélite com um pluviômetro
  exige corrigir isso ou usar raios generosos.

## Fontes analisadas
| Ref | Ano | Venue | Dados | Método | Resultado principal | Limitações | Relevância | Lido? |
|---|---|---|---|---|---|---|---|---|
| [Fan et al.](https://arxiv.org/abs/2310.16015) ([AIES](https://journals.ametsoc.org/view/journals/aies/3/3/AIES-D-23-0098.1.xml)) | 2024 | AIES | GOES-16 ABI bandas 8–14 (IR), 1,5 km, recortes 48×48 km; rótulo de iniciação = primeiro eco ≥35 dBZ no radar MRMS; Grandes Planícies (EUA), verão 2020–21 | ResNet probabilística vs regressão logística; SHAP para explicar | Lead 10 min: ResNet AUC 0,855, CSI 0,723, FAR 0,236 (logística: 0,758/0,666/0,302). Habilidade cai "exponencialmente" com o lead; vantagem some perto de 60 min. Sinais: vapor d'água em níveis baixos/médios aparece antes, depois resfriamento forte do topo. Código: [CIML](https://github.com/dxf424/CIML) | Só até 1 h; dados balanceados artificialmente; cirros escondem iniciações; uma só imagem por amostra | **alta** (método e canais) | parcial (~50% verbatim) |
| [Erdmann & Poelman](https://nhess.copernicus.org/articles/25/1751/2025/nhess-25-1751-2025.html) | 2025 | NHESS | GOES-16 GLM + ABI; relatos de tempo severo (EUA) | *Lightning jumps* e *dives* por tempestade | Tempestades com jump: topos ~20 K mais frios e taxa de chuva convectiva **23 mm/h**, >3× as sem jump. Cita trabalho anterior: jump do GLM prevê tempo severo com **CSI ≈ 0,5 e antecedência média > 30 min** | Muitos eventos severos sem jump; eficiência do GLM varia por região | **alta** | parcial (~30% verbatim) |
| [Villagran Asiares et al.](https://meetingorganizer.copernicus.org/ECSS2025/ECSS2025-99.html) | 2025 | ECSS (resumo) | Jumps (rede WWLLN) 2009–2023; Argentina, Uruguai, Sul do Brasil | Algoritmo Georayos (DBSCAN) | Antecedência média **29,3 min**; >60% dos jumps precederam eventos severos | Granizo/vento/tornado, não chuva; resumo apenas | média | só resumo |
| [Calvetti et al.](https://meetingorganizer.copernicus.org/ECSS2025/ECSS2025-256.html) | 2025 | ECSS (resumo) | GOES GLM, enchentes RS mai/2024 | Densidade de raios × chuva | Raios associados a **87%** dos eventos de chuva; jump "minutos antes" das maiores intensidades | Resumo apenas; sem métricas | média (Brasil, chuva) | só resumo |
| Alcântara et al. 2023 ([NHESS](https://nhess.copernicus.org/articles/23/1157/2023/), pesq. 002) | 2023 | NHESS | IR geoestacionário fundido 4 km/30 min; radar Pico do Couto; pluviômetros | Estudo de caso 15/02/2022 | Célula formou-se "exatamente sobre o centro" de Petrópolis, com deslocamento quase nulo — radares não permitiram acompanhamento antecipado | Não usou GLM nem ABI em resolução nativa | **alta** (caso) | parcial |
| TUPANN, Hydronn, RRQPE | 2022–25 | — | — | ver [pesquisa 001](001-estado-da-arte-nowcasting.md) | Nowcasting/estimativa de chuva por satélite; subestimam extremos orográficos | — | alta | ver 001 |
| INPE/CPTEC [SOS/ForTraCC](https://presentations.copernicus.org/EGU2012/EGU2012-2796_presentation.pdf) e [GOES-16 rapid scan no Sudeste](https://repository.library.noaa.gov/view/noaa/54481) | 2012–2020 | — | — | Rastreamento de células por IR | Conceito de nowcasting operacional no Brasil | Antigos; status atual não confirmado | baixa | só snippet |

### Dados — verificados direto no repositório público da NOAA na AWS (2026-11-28)
| Produto | Caminho (bucket `noaa-goes16`, a partir de abr/2025 `noaa-goes19`) | Frequência | Tamanho (disco inteiro) |
|---|---|---|---|
| ABI L2 CMIP, banda 13, Full Disk | `ABI-L2-CMIPF/AAAA/DDD/HH/OR_ABI-L2-CMIPF-M6C13_G16_*.nc` | 10 min (modo 6) | **~27 MB/imagem** (~160 MB/h) |
| ABI L2 CMIP, 16 bandas | idem, C01–C16 | 10 min | **~6 GB/h** |
| GLM L2 LCFA (raios) | `GLM-L2-LCFA/AAAA/DDD/HH/` | arquivos de 20 s | **~68 MB/h** (180 arquivos) |
| ABI L2 RRQPE (chuva estimada) | `ABI-L2-RRQPEF/AAAA/DDD/HH/` | 10 min | ~1,7 MB/imagem |

`DDD` = dia do ano (15/02 = 046). Só o **Full Disk** cobre o Brasil — os setores CONUS (5 min) e
mesoescala (1 min) ficam sobre os EUA. O GOES-19 substituiu o GOES-16 como GOES-East em abr/2025
(pesquisa 003); mesmo instrumento e posição; histórico do GOES-16 continua no bucket `noaa-goes16`.
Ferramentas: [goes2go](https://pypi.org/project/goes2go/) (busca e download por período; recorte é
feito depois, com xarray) ou acesso direto via `s3fs` (sem login).

## O que a literatura converge / onde diverge
**Converge:**
1. Os melhores sinais de iniciação no IR são **vapor d'água em níveis baixos/médios** (bandas 8–10),
   seguido de **resfriamento rápido do topo** (banda 13) e **glaciação** (diferenças 11–13 / 14–13).
2. **Lightning jump** antecede tempo severo em **~30 min em média** (EUA e América do Sul), e tempestades
   com jump têm chuva ~3× mais intensa.
3. A antecedência do satélite é **curta**: o ganho sobre métodos simples aparece em 10–60 min e some depois.

**Diverge / atenção para Petrópolis:**
- Quase tudo foi validado nos EUA, com radar como verdade. Na América do Sul só há resumos de conferência.
- Nenhum trabalho encontrado analisou GLM ou ABI nativo no evento de 2022.
- *Eu infiro*: num evento orográfico que nasce parado sobre a cidade, o raio e o resfriamento do topo
  podem aparecer **junto** com a chuva, não antes. **É exatamente isso que o teste precisa medir.**

## Opções para o teste nos eventos de 2022
Comum a todas: janelas de 12 h (12h–24h UTC) em 15/02 e 20/03/2022, recorte de ~200×200 km em torno
de Petrópolis, linha do tempo por estação (sul e vizinhas) comparando chuva × sinais do satélite.

### Opção A — Mínimo interpretável: banda 13 + GLM (+ RRQPE)
Para cada estação: BT mínima e taxa de resfriamento num raio de 15–20 km (cobre a paralaxe);
nº de raios por 5 min num raio de 20 km; detecção de *jump*; RRQPE como comparação.
- **Prós:** os dois sinais mais estudados e mais fáceis de entender; responde as perguntas do ADR 0007
  (antecedência; Morin/Mosela). **Download ~4,5 GB** (2 dias × 12 h × [160 MB ABI + 68 MB GLM + 10 MB RRQPE]); roda em CPU local.
- **Contras:** deixa de fora o vapor d'água (bandas 8–10), que segundo Fan et al. aparece primeiro.

### Opção A+ — A + banda visível 2 (0,64 µm, 0,5 km) — *acrescentada após a pergunta do usuário*
Pergunta central refinada (2026-11-28): **quanto tempo entre os primeiros sinais de formação/crescimento
das nuvens sobre a cidade e o início da chuva?** Os cúmulos jovens são pequenos (poucos km) — o IR de 2 km
quase não os vê; o **visível de 0,5 km** vê (só de dia; o evento de 15/02 começou ~15h15 local, com sol).
[Mecikalski & Bedka (2006)](https://www.nsstc.uah.edu/uahci/docs/MecikalskiBedka2006.pdf) definem a iniciação
como o primeiro eco ≥35 dBZ no radar e monitoram cúmulos em crescimento (visível 1 km + IR) em intervalos de
15–30 min; trabalhos seguintes relatam antecedência **≥30 min** antes do primeiro eco (só snippet).
- **Custo:** a banda 2 do Full Disk tem **~485 MB por imagem** (~2,9 GB/h, verificado no bucket). Janela de
  ~5 h por evento → ~15 GB por dia de evento. *Eu infiro* que dá para ler só o pedaço de Petrópolis direto da
  nuvem (os NetCDF são divididos em blocos), baixando uma fração disso — precisa ser testado.

### Opção B — Conjunto do Fan et al.: bandas 8–14 + GLM (+ RRQPE)
- **Prós:** inclui o sinal mais precoce (vapor d'água) e a glaciação; já prepara as entradas do modelo.
  **Contras:** ~7× mais download (~25–30 GB) e mais coisas para interpretar de uma vez.

### Opção C — Só produtos prontos (RRQPE, altura do topo, raios)
- **Prós:** quase nada para baixar. **Contras:** o RRQPE subestima extremos orográficos (pesquisa 001)
  e esconde *por que* o satélite viu ou não viu o evento — perde o valor didático e diagnóstico.

## Recomendação (e por quê)
**Opção A**, com o RRQPE junto (é barato). É o passo pequeno que responde à pergunta central —
*o satélite viu a tempestade antes da chuva?* — com sinais que conseguimos explicar. Se o resultado
for promissor, ampliamos para as bandas de vapor d'água (B) ao montar as entradas do modelo.
Código pequeno em `src/petropolis_nowcast/satelite.py` (download por período + recorte) e um notebook 03.

## Perguntas em aberto
1. Em 15/02/2022, o primeiro raio e o resfriamento do topo vieram antes ou junto com a chuva forte?
2. Havia nuvem profunda e raios sobre Morin e Mosela quando os pluviômetros marcaram zero?
3. Corrigir a paralaxe (precisa da altura do topo, produto ACHA) ou basta um raio maior?
4. A pasta "Descargas Atmosféricas" do INEA (pesquisa 005) traz raios de rede de solo? Pode complementar o GLM.
5. A eficiência de detecção do GLM é boa sobre o Sudeste do Brasil? (literatura: varia por região)

## Referências (links)
Ver tabela acima e [referencias.bib](referencias.bib).
