# 010 — Satélite GOES (ABI + GLM) como variáveis do modelo: o que extrair, como avaliar com histórico curto e como baixar
Data: 2026-12-06 · Status: decidido (ADR 0013 — D1-A, D2-A, D3-A)

## Pergunta
Como transformar as imagens do GOES-16/19 (topo das nuvens no ABI, raios no GLM) em variáveis para a logística de referência (ADR 0011/0012)? O alvo continua o mesmo: P(chuva ≥ 40 mm/h no sul em 1–3 h). O documento cobre quatro pontos:
- **o que extrair, onde e com que tempo de atraso**;
- **como medir o ganho de forma honesta**, se o satélite só existe a partir de 2017/2018;
- se é preciso sair da resolução horária para enxergar esse ganho;
- **o custo de baixar** várias temporadas.

## Por que importa para Petrópolis
- **O degrau 4 (logística com chuva + atmosfera) melhorou pouco nos temporais de tarde.**
  - Esses temporais são 79% dos episódios ≥ 40 mm, com início entre 12h e 21h local.
  - Eles nascem rápido. Nem os pluviômetros nem a sondagem veem a nuvem se formando.
- **O satélite vê justamente isso.** No 15/02/2022 (ADR 0009, notebook 03):
  - o topo da nuvem começou a crescer rápido ~30–45 min antes da chuva forte;
  - o primeiro raio veio 7–25 min antes.
  - Em 20/03/2022, o primeiro raio veio 20–50 min antes.
- **Esses dois casos não bastam.** Falta saber se o sinal aparece na maioria dos episódios e, sobretudo, **quantas vezes ele aparece sem temporal depois** (alarmes falsos). Topo frio e raio são comuns no verão; chuva ≥ 40 mm/h no sul é rara.

### Conceitos rápidos (complementam a [pesquisa 006](006-satelite-goes-glm.md))
- **Taxa de resfriamento do topo:**
  - quanto a temperatura de brilho do topo da nuvem cai em 10–30 min;
  - o topo sobe e esfria quando a corrente ascendente está ganhando força;
  - é o sinal mais antigo e mais usado de "tempestade crescendo".
- **"Campos de interesse" (SATCAST, Mecikalski & Bedka 2006):** uma lista de testes simples, cada um com um limiar. Por exemplo: topo abaixo de 0 °C, queda de mais de 4 K em 15 min, diferenças entre canais que indicam gelo. Quando vários testes passam juntos, a iniciação é provável.
- **Densidade de raios / taxa de flashes:** número de relâmpagos por minuto numa área. Mede indiretamente a força da corrente ascendente e a quantidade de gelo na nuvem.
- **Lightning jump:**
  - um salto brusco na taxa de flashes;
  - o algoritmo clássico ("2σ") dispara quando o aumento passa de 2 desvios-padrão da variação recente.
- **Paralaxe:**
  - o satélite vê Petrópolis de lado, a ~44° da vertical;
  - por isso, o topo de uma nuvem alta aparece **deslocado ~10–14 km** da posição real, para longe do satélite, ou seja, para sudeste (pesquisa 006);
  - o GLM já entrega os raios corrigidos (Leinonen et al. 2022); o ABI não.

## Fontes analisadas
| Ref | Ano | Venue | Dados | Método | Resultado principal | Limitações | Relevância | Lido? |
|---|---|---|---|---|---|---|---|---|
| [Cintineo et al. — ProbSevere + raios](https://doi.org/10.1175/WAF-D-17-0099.1) | 2018 | Weather and Forecasting | GOES-13/15, radar MRMS, raios ENTLN, modelo RAP; EUA 2014–16 | Classificador naive Bayes por tempestade. Satélite = **maior taxa de crescimento do topo** (emissividade) e de glaciação, **na janela das últimas 2,5 h**. Raios = taxa total de flashes por minuto, combinada com o cisalhamento do vento | Incluir raios: **POD +0,1, CSI +0,01, antecedência mediana +5 min**. O ProbSevere teve CSI 0,27 (NWS: 0,35), mas **antecedência mediana de 35 min contra 17 min do NWS**. Paralaxe: **altura fixa de 9 km** | Tempo severo (granizo, vento, tornado), não chuva; EUA, com radar | **alta** (desenho das variáveis) | sim (resumo, seç. 2–4, conclusão) |
| [Cintineo et al. — ProbSevere v2](https://doi.org/10.1175/WAF-D-19-0242.1) | 2020 | Weather and Forecasting | idem + GOES-16 | Um naive Bayes por ameaça | A v2 tem CSI maior que a v1 em todas as ameaças. O limiar ótimo muda de região para região | Não encontrei números do GLM isolado | média | parcial (resumo) |
| [Leinonen et al.](https://nhess.copernicus.org/articles/22/577/2022/) (pesq. 009) | 2022 | NHESS | ~88 mil amostras de tempestades; GOES-16 ABI e GLM, radar, ECMWF; EUA 2020 | GBM. Por variável: **média, desvio, p10 e p90 num círculo em torno da tempestade** (o resumo extraído diz 25 km de diâmetro). GLM em grade de 1 km, por 5 min, já corrigido de paralaxe. ABI corrigido com a altura do topo (L2) | Satélite ajuda em **todos** os alvos e é "alternativa viável onde não há radar". Sem radar, para eco ≥ 45 dBZ: erro 20,0% com ABI+GLM+modelo, contra 38,3% da climatologia. GLM é muito útil para prever raio e pouco para outros alvos | Tem radar; uma temporada | **alta** | parcial (seç. 1–2.2 literal; 3–5 por resumo) |
| [Lin et al. — MAGPIE-Net](https://arxiv.org/abs/2608.17753) | 2026 | arXiv (preprint) | Satélite chinês FY-4A, 8 canais IR; 987 estações; China, mai–set, 2018–2023; split por ano | Rede neural. **Alvo por vizinhança de estação:** chuva ≥ 20 ou 50 mm/h num raio de 40/20/10 km, nas janelas 0–1, 1–2 e 2–3 h. Usa 4 imagens (t−60 a t−15 min) e máscaras de iniciação (T10,7 < 273 K e resfriamento ≤ −4 K) | 40 km / 20 mm/h: CSI 0,37 / 0,30 / 0,24 em 0–1 / 1–2 / 2–3 h. **65% dos episódios detectados, antecedência média 65 min.** Sem as máscaras de iniciação: 57% e 59 min (dado do resumo extraído) | Sem baseline linear nem calibração. Os próprios autores dizem que é **mais fraco para extremos localizados com raio pequeno e limiar alto** (o nosso caso) | **alta** (problema mais parecido com o nosso) | parcial (resumo, seç. 1–2, início da 3 literais) |
| [Beneti, Castelo Branco, Pavam & Calvetti](https://meetingorganizer.copernicus.org/ECSS2025/ECSS2025-42.html) | 2025 | ECSS (resumo) | GOES-16/19 ABI + GLM; grade de 10 km | **Logística e classificadores lineares regularizados**, com taxa de resfriamento do topo, diferenças entre canais e densidade de raios. Validação cruzada em blocos de espaço e tempo | Previsão de raios até 120 min; escolha explícita por modelos interpretáveis. Sem números no resumo | Só o resumo | média (grupo brasileiro; mesma escolha de modelo) | só resumo |
| [Lang et al. — RELAMPAGO](https://doi.org/10.1175/JTECH-D-20-0005.1) | 2020 | J. Atmos. Oceanic Technol. | Rede de referência de raios (LMA, 11 estações), Córdoba (Argentina), nov/2018–abr/2019 | Compara com o GLM | Eficiência de detecção do GLM **até 90%** para flashes grandes, **menor para flashes pequenos ou baixos** e durante descargas no topo das tempestades mais fortes (chegou a ~30% em alguns períodos). "Função forte da evolução da tempestade" | Argentina; 2 dias comparados | **alta** (América do Sul) | sim (resumo, trechos dos resultados) |
| [Curtis, Carey & Schultz — lightning jump com GLM](https://ams.confex.com/ams/2019Annual/webprogram/Paper351843.html) | 2019 | AMS Annual Meeting (pôster) | GLM reprocessado, 930 tempestades, EUA 2017 | Algoritmo de jump 2σ aplicado ao GLM | 2σ: POD 67,9%, **FAR 82,2%**, CSI 0,16. Melhor ajuste: 1,1σ e ≥ 25 flashes/min, CSI 0,22. O GLM conta 2–5× menos flashes que a rede LMA nas tempestades severas. "Será preciso revisitar o algoritmo para o GLM" | Pôster; GLM ainda em calibração | média | sim (pôster inteiro) |
| [Fan et al.](https://arxiv.org/abs/2310.16015) (pesq. 006) | 2024 | AIES | GOES-16 bandas 8–14 | Rede neural (ResNet) × logística | Com 10 min de antecedência, a logística já chega a 89% da AUC da rede neural (0,758 × 0,855). A vantagem da rede some perto de 60 min | Até 1 h | alta | parcial |
| [Erdmann & Poelman](https://nhess.copernicus.org/articles/25/1751/2025/nhess-25-1751-2025.html) (pesq. 006) | 2025 | NHESS | GLM + ABI | Jumps por tempestade | Tempestades com jump: chuva ~3× mais intensa; antecedência média > 30 min para tempo severo | EUA | alta | parcial |
| [Bourscheidt & Ramos](https://meetingorganizer.copernicus.org/EGU2020/EGU2020-20588.html) | 2020 | EGU (resumo) | GLM × radar, Sudeste e Centro-Oeste do Brasil | GLM como indicador de chuva forte, em pixel e em bacia | Sem números no resumo | Só o resumo | baixa | só resumo |
| [Gilleland](https://impacts.ucar.edu/en/publications/bootstrap-methods-for-statistical-inference-part-i-comparative-fo/) | 2020 | J. Atmos. Oceanic Technol. | — | Bootstrap para **comparar dois modelos** com dados dependentes | Bootstrap simples falha quando as séries são dependentes. É preciso reamostrar **em blocos e em pares** (os dois modelos com os mesmos blocos) | Foco em variáveis contínuas | média (método) | só resumo |

**Não consegui ler:** Mecikalski & Bedka (2006), cujo link deu 404. Os limiares do SATCAST citados aqui vêm do MAGPIE-Net, que os usa (T10,7 < 273 K, resfriamento ≤ −4 K em 15 min).

## O que verifiquei nos nossos dados e no repositório da NOAA (2026-12-06)
- **Disponibilidade no bucket `noaa-goes16`:**
  - ABI L2 (CMIP) desde 2017. O GOES-16 só chegou à posição definitiva em dez/2017; até abr/2019 o disco inteiro era a cada **15 min**, depois a cada **10 min**.
  - **GLM desde 13/02/2018.**
  - Altura do topo (ACHA), índices de estabilidade (DSI) e chuva estimada (RRQPE) só desde **dez/2019**. Por isso não servem para a série toda.
- **Episódios ≥ 40 mm no sul (alerta regional, notebook 06):**

| Ano hidrológico | 2017/18 | 2018/19 | 2019/20 | 2020/21 | **Desenvolvimento com satélite** | Teste 2021/22–2025/26 |
|---|---|---|---|---|---|---|
| Episódios ≥ 40 mm | 16 | 15 | **0** | 4 | **35** (27 com GLM) | 33 |
| Episódios ≥ 20 mm | 42 | 36 | 9 | 33 | **120** | 148 |

  - 86% dos episódios ≥ 40 mm caem entre novembro e março; 79% começam entre 12h e 21h local.
  - O desenvolvimento ficaria com só **3 temporadas que têm eventos**. Isso é o centro do problema de avaliação.
- **Custo medido** (download só do pedaço de Petrópolis, que o código do notebook 03 já faz):
  - **ABI banda 13:** 18 imagens em 28 s com 8 conexões, ~1,6 s por imagem. Uma temporada nov–mar (~21,7 mil imagens) leva **~10 h por banda**. O recorte de 200 × 200 km ocupa ~36 KB por imagem, **< 1 GB por temporada**.
  - **GLM:** 90 arquivos (30 min) em 3 s, cerca de **6 h por temporada nov–mar**. Guardamos só a lista de raios do recorte (MB).
  - Nada de terabytes. **Corrijo o que eu disse antes ("> 500 GB"):** como só baixamos o pedaço do recorte, o problema é **tempo**, não disco. São ~4 dias de máquina ligada para a banda 13 + GLM em 9 temporadas, ou ~2 dias só em nov–mar. Dá para rodar em segundo plano, retomando de onde parou.

## O que a literatura converge / onde diverge
**Converge:**
1. **Variáveis por vizinhança, não por pixel.** Todos resumem o satélite numa área em torno do alvo:
   - estatísticas como mínimo, percentis e fração abaixo de um limiar;
   - raios de 10–40 km (Leinonen; MAGPIE-Net; ProbSevere por objeto de tempestade).
   O raio absorve a paralaxe e o erro de posição.
2. **A tendência vale mais que o valor do momento.** O ProbSevere usa a **maior taxa de crescimento das últimas 2,5 h**; o MAGPIE-Net, o resfriamento em 15 min; o SATCAST, as quedas em 15 e 30 min. Um topo frio parado (bigorna velha) é bem menos informativo que um topo esfriando.
3. **Raios acrescentam pouco no total, mas ganham antecedência.** No ProbSevere: CSI +0,01, mediana +5 min.
4. **O "lightning jump" como regra binária tem muitos alarmes falsos com o GLM** (FAR 75–82%, Curtis et al.). O GLM também perde flashes pequenos e conta menos nas tempestades mais fortes (Lang et al.). **Taxas e tendências contínuas** entram melhor num modelo do que a bandeira "houve jump".
5. **Modelos lineares com variáveis bem escolhidas são escolha corrente** (Beneti et al. 2025; a logística de Fan et al. chega a 89% da AUC da rede neural).

**Diverge / lacunas:**
- **Nenhum trabalho encontrado mede o ganho do satélite sobre pluviômetros para chuva ≥ 40 mm/h no Brasil.** O mais próximo é o MAGPIE-Net, na China, que admite ser fraco justamente em extremos localizados com limiar alto.
- **Correção da paralaxe:** o ProbSevere usa altura fixa de 9 km; o Leinonen, a altura medida pelo produto ACHA, que para nós só existe desde dez/2019.
- **Hora do dia (ADR 0009):** topo frio e raios têm um ciclo diário forte, com mais tarde.
  - *Eu infiro* que aqui isso é física, não atalho: o satélite observa **a própria tempestade**, enquanto a umidade crua (notebook 07) só marcava a hora.
  - Mesmo assim, o teste do relógio deve ser repetido e reportado.

## Opções para o projeto
São quatro decisões; para cada uma, uma recomendação.

### D1 — Que variáveis extrair
**Comum:**
- **Áreas:**
  - um **disco local** de ~25 km de raio em torno do 1º distrito, com centro deslocado pela paralaxe de uma nuvem de 9 km (como no ProbSevere; o GLM não precisa de deslocamento);
  - um **setor a montante**: um anel ao sul e sudoeste, sobre a Baixada e a baía, de onde vem o ar (pesquisa 007).
- **Atraso:** cada linha da hora t só usa imagens cujo varredura começou até t − 15 min. Uso essa margem por precaução, porque o disco inteiro leva 10 min para ser varrido e ainda há o processamento. *Não achei o atraso operacional documentado; é uma escolha conservadora minha.*

**Opção A — Mínimo: banda 13 + GLM, ~10 variáveis por área**
- **ABI banda 13:**
  - temperatura do topo: mínimo e p10;
  - fração da área abaixo de 235 K (−38 °C, nuvem profunda);
  - **maior resfriamento em 15 e 30 min** (queda do p10) na última hora.
- **GLM:**
  - flashes nos últimos 15 min e nos 15–60 min antes;
  - tendência, ou seja, a diferença entre as duas taxas;
  - área média dos flashes.
- **Prós:** são os sinais que já vimos funcionar em 2022 (notebook 03) e os mais estudados; pouca coisa para entender; ~10 h de download por temporada.
- **Contras:** deixa de fora o vapor d'água e a glaciação, que segundo Fan et al. aparecem **primeiro**.

**Opção B — A + vapor d'água e glaciação (bandas 8, 9, 10, 11 e 14)**
- **Acrescenta:**
  - as diferenças entre canais do SATCAST (6,2 − 10,3 µm; 11,2 − 10,3 µm) e as tendências delas;
  - a fração de pixels que cumprem os critérios de iniciação.
- **Prós:** sinais potencialmente mais precoces.
- **Contras:**
  - **~5–6× mais download**, ~2–3 dias por temporada;
  - dobra o número de variáveis com só 35 episódios, o que aumenta o risco de decorar;
  - mais coisas para interpretar de uma vez.

### D2 — Como avaliar com histórico curto
**Opção A — Subestudo na era do satélite, com o teste intocado**
- **Validação cruzada:** um ano hidrológico por vez, só em dez/2017–jun/2021 (4 folds; 2019/20 não tem episódio ≥ 40 mm).
- **Comparação em pares, nas mesmas horas:** logística sem satélite × logística com satélite.
- **Intervalo de confiança:** bootstrap pareado reamostrando **dias com chuva** (Gilleland 2020), para saber se a diferença é real ou sorte.
- **Dois truques contra a falta de dados:**
  1. **"Satélite como ajuste".** A logística de referência, treinada nos 10 anos, vira uma variável fixa (offset). O novo modelo só aprende os pesos do satélite sobre ela, ou seja, poucos parâmetros com poucos dados. *Eu infiro*; é uma técnica padrão de estatística (offset / stacking), não vi isso em nowcasting.
  2. **Escolher variáveis com ≥ 20 mm** (120 episódios) e **confirmar em ≥ 40 mm** (35).
- **Prós:** respeita o ADR 0011; o teste (33 episódios, todos com satélite) continua sendo o juiz final.
- **Contras:** com 35 episódios, o intervalo de confiança vai ser largo. Só ganhos grandes (por exemplo, +10 pontos em "avisados antes") vão aparecer como claros.

**Opção B — Mover a fronteira do teste para 2023-07-01 (antes de abrir o teste)**
- **Mudança:**
  - o desenvolvimento passa a ser 2017/18–2022/23, com **50 episódios** ≥ 40 mm;
  - o teste fica com 2023/24–2025/26, **18 episódios**, e já inclui a troca para o GOES-19.
- **Prós:**
  - mais dados para escolher variáveis;
  - os eventos de 2022 já foram "vistos" pelo satélite no notebook 03, então não são cegos para essa fase de qualquer forma.
- **Contras:**
  - teste muito pequeno;
  - mexe numa regra já decidida, o que abre precedente;
  - o 15/02/2022 sai do teste.

### D3 — Resolução no tempo
**Opção A — Continuar horária agora; passar a 15 min só se o satélite mostrar ganho**
- **Prós:** usa todo o pipeline atual (controle de qualidade, alvo, avaliação); responde rápido à pergunta "acrescenta alguma coisa?".
- **Contras:** um aviso dado 30 min antes ainda conta como "avisado antes", mas aparece como **0 min garantidos** na métrica de ≥ 20 min. **Subestima justamente o ganho que o satélite promete.**

**Opção B — Passar já para 15 min** (INEA a cada 15 min, CEMADEN agregado a 15 min; chuva em janela móvel de 60 min, com emissão a cada 15 min, como faz o MAGPIE-Net)
- **Prós:** mede a antecedência que importa (20–30 min).
- **Contras:**
  - refazer o controle de qualidade (ADR 0006 é horário), o alvo e as baselines em 15 min;
  - é uma fase inteira antes de saber se o satélite ajuda.

### D4 — Pipeline (recomendação única, sem alternativa real)
- **Recortes:** guardar **recortes de 200 × 200 km** (banda 13: < 1 GB por temporada) e a **lista de raios** do recorte, por dia, num processo que retoma de onde parou.
- **Variáveis:** calcular depois, a partir dos recortes. Assim dá para mudar raio, limiar ou paralaxe sem baixar de novo, e os mesmos recortes servem para uma rede neural na Fase 4.
- **Onde rodar:** no computador local, em segundo plano.
- **Ordem:** primeiro nov–mar da era de desenvolvimento (~2 dias de download para a banda 13 + GLM), depois o teste.

## Recomendação (e por quê)
- **D1 = A (mínimo).** Já vimos esses sinais funcionarem em 2022. Com 35 episódios, menos variáveis é mais seguro. As bandas de vapor (B) ficam para depois, se A mostrar ganho.
- **D2 = A (subestudo na era do satélite, satélite como ajuste, seleção em ≥ 20 mm), com o teste intocado.** Prefiro aceitar um intervalo de confiança largo a encolher o teste para 18 episódios. É também a regra que combinamos.
- **D3 = A (horária primeiro).** É o passo pequeno. Vou reportar à parte "avisados antes" (que capta o ganho de 20–40 min) e "≥ 20 min garantidos" (que não capta), deixando claro esse limite. Se o satélite ajudar, a mudança para 15 min vira o passo seguinte, com motivo concreto.
- **D4 conforme acima.**
- **Expectativa honesta:**
  - ganho **moderado**, concentrado nos temporais de tarde, mais em "avisados antes" do que em "≥ 20 min garantidos";
  - e é bem possível que **também aumentem os alarmes falsos**, porque topo frio e raio sem chuva ≥ 40 mm são comuns.
  - É isso que precisamos medir.

## Perguntas em aberto
1. ~~2019/20 sem episódio ≥ 40 mm: real ou falha?~~ **Falha de dados** (mediana de 4 estações do sul; 40% das horas com alvo válido) — ADR 0013.
2. **Paralaxe:** altura fixa de 9 km ou maior, já que topos de tempestade aqui chegam a 14–16 km? Testar 2–3 valores na escolha com ≥ 20 mm.
3. **Raios de rede de solo:** a pasta "Descargas Atmosféricas" do INEA (pesquisa 005) pode cobrir os flashes pequenos que o GLM perde (Lang et al.).
4. **Troca GOES-16 → GOES-19 (abr/2025):** checar se há salto nas estatísticas ao fim do teste.

## Referências (links)
Ver tabela acima e [referencias.bib](referencias.bib).
