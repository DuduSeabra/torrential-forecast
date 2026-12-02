# 008 — Protocolo de avaliação e baselines (Fase 3)
Data: 2026-12-01 · Status: decidido (ADR 0011)

## Pergunta
Como dividir os dados no tempo, que métricas usar e contra quais baselines comparar uma previsão
**probabilística** de chuva torrencial (P[chuva em 1 h ≥ 10/20/40 mm], ADR 0004) nos **pluviômetros do sul**
(ADR 0008), de 0 a 3 h à frente, de forma honesta para eventos raros?

## Por que importa para Petrópolis
- Eventos raros: horas ≥ 40 mm/h são ~0,01% das horas; acurácia e ROC-AUC enganam (um modelo que diz sempre
  "não" acerta 99,99%).
- Autocorrelação: horas vizinhas e estações vizinhas são quase iguais; sortear horas para treino/teste
  "vaza" o mesmo evento para os dois lados e infla o resultado.
- O que importa para a Defesa Civil é **por evento**: o alerta saiu? com quantos minutos? quantos alarmes
  falsos por estação chuvosa? (critério 20–30 min, ADR 0009).
- Sem baseline, não dá para saber se um modelo de IA acrescenta algo ao "óbvio" (ex.: "já está chovendo forte
  na Raiz da Serra").

### Conceitos rápidos
- **Brier score:** erro quadrático médio da probabilidade (0 = perfeito). **Brier skill score (BSS)**: quanto
  melhor que a climatologia (0 = igual, 1 = perfeito, < 0 = pior).
- **Confiabilidade (calibração):** quando o modelo diz 30%, chove forte em ~30% das vezes? Vê-se no diagrama de confiabilidade.
- **POD / FAR / CSI:** acertos sobre eventos; falsos alarmes sobre alertas; acertos sobre (acertos+falsos+perdas).
  Exigem escolher um limiar de probabilidade para "alertar".
- **SEDI:** índice para eventos raros que não "desaba" quando o evento fica muito raro (ao contrário do CSI).
- **PR-AUC:** área sob a curva precisão × revocação — mais informativa que ROC-AUC quando a classe positiva é rara.

## Fontes analisadas
| Ref | Ano | Venue | Dados | Método | Resultado principal | Limitações | Relevância | Lido? |
|---|---|---|---|---|---|---|---|---|
| [Mostajabi et al.](https://doi.org/10.1038/s41612-019-0098-0) | 2019 | npj Clim Atmos Sci | 12 estações meteorológicas suíças, 10 min, 2006–2017 (pressão, temperatura, umidade, vento) | XGBoost: raio a até 30 km nos próximos 0–10, 10–20, 20–30 min | **Divisão:** 2006–2009 para treino/ajuste com validação cruzada **"um ano por vez"** (cada fold = um ano, para evitar vazamento por correlação temporal); **2010–2017 como teste**. Baselines: **persistência** (bom só para 0–10 min), limiar de **CAPE** e de campo elétrico (limiares escolhidos para maximizar o CSI). ML melhor que todos os baselines nas três antecedências; POD > 71%. Métricas: POD, FAR, CSI, HSS | Raio, não chuva; números exatos só em figuras | **alta** (desenho quase igual ao nosso) | sim (PDF) |
| [Roberts et al.](https://pred.uni-regensburg.de/id/eprint/1455/) | 2017 | Ecography | — | Revisão de validação cruzada com dependência | Ignorar a estrutura temporal/espacial "resulta em séria subestimação do erro"; **recomendam validação em blocos** sempre que houver dependência; alerta: blocos podem forçar extrapolação | — | alta (método) | só resumo |
| Ferro & Stephenson, *Extremal Dependence Indices* | 2011 | Weather and Forecasting | — | EDI/SEDI | Segundo fontes secundárias ([ECMWF](https://www.ecmwf.int/sites/default/files/elibrary/2014/10909-verification-extreme-weather-events-discrete-predictands.pdf)): índices que não degeneram para eventos raros; SEDI recomendado pela OMM para eventos raros | — | média | **não lido** (403) |
| [NRC — NWS Flash Flood Verification](https://www.nationalacademies.org/read/11128/chapter/16) | 2005 | National Academies | — | Verificação de alertas de enxurrada nos EUA | Verificação **por evento e área**: alerta verificado / evento sem alerta / alerta não verificado; **antecedência** = início do evento − emissão do alerta; negativa → 0; evento sem alerta conta como 0 na média; reporta também % de eventos com antecedência > 0; eventos a < 30 min um do outro na mesma área = duplicados | Escala de condado; fórmulas de POD/FAR não estão no apêndice | **alta** (avaliação por evento) | sim |
| Pesquisa [001](001-estado-da-arte-nowcasting.md) | — | — | — | — | Métricas de campo (CSI/FSS por limiar, CRPS); CSI em chuva extrema tipicamente 0,01–0,3; métricas de campo inteiro escondem células convectivas (Ritvanen 2025) | Modelos em grade | média | sim |

## O que a literatura converge / onde diverge
- **Converge:** (1) dividir **por blocos de tempo** (anos/estações chuvosas), nunca por horas sorteadas;
  (2) teste em período **posterior** e intocado; (3) comparar com **persistência** e com um **limiar de índice
  atmosférico** (CAPE/K) antes de qualquer ML; (4) para eventos raros, reportar POD/FAR/CSI **e** um índice que
  não degenere (SEDI) ou PR-AUC; (5) para alertas, avaliar **por evento**, com antecedência.
- **Diverge:** limiar de alerta escolhido para maximizar CSI (Mostajabi) vs escolhido pelo custo de falso alarme
  (operacional). *Eu infiro* que, para a Defesa Civil, o limiar deve ser escolhido por **alarmes falsos aceitáveis
  por estação chuvosa** — decisão que precisa de você (e, idealmente, da Defesa Civil).

## Desenho proposto (comum às opções)
**O que se prevê:** a cada hora `t`, para cada estação do sul, P(chuva na hora `t+h` ≥ L), com h = 1, 2, 3 h e
L = 10, 20, 40 mm (ADR 0004), usando só dados até `t` (horários na 1ª versão; 10–15 min depois). Alvo =
chuva **após o QC** (notebook 05).

**Métricas** (relatório padrão do projeto):
1. *Probabilísticas:* Brier e **BSS vs climatologia**, diagrama de confiabilidade, **PR-AUC** (ROC-AUC só como apoio).
2. *Alerta (limiar escolhido na validação):* POD, FAR, CSI, viés de frequência, SEDI.
3. *Por evento (estilo NWS):* para cada episódio do catálogo, o alerta saiu? **antecedência** em relação ao
   início da chuva forte (sem alerta = 0); % de episódios com antecedência ≥ 20 min e ≥ 30 min (ADR 0009);
   **alertas falsos por estação chuvosa**.
4. *Estratificado:* por limiar (10/20/40), antecedência (1/2/3 h), período do dia (tarde × noite — ADR 0009),
   estação e rede.

**Escada de baselines** (cada degrau precisa ser vencido pelo seguinte):
1. **Climatologia**: P(L) por estação × mês × hora local (só aqui a hora entra — como referência, não como modelo).
2. **Persistência probabilística**: P(L | chuva na última hora na própria estação).
3. **Persistência espacial**: P(L | maior chuva na última hora entre as estações do sul e na Raiz da Serra).
4. **Ambiente + precursores** (regressão logística com poucas variáveis): K, TT, água precipitável (sondagem),
   pressão/vento sul em Copacabana, umidade em Xerém, chuva na Raiz da Serra (ADR 0010).
5. **Gradient boosting** (LightGBM) com todas as variáveis tabulares — o "baseline forte" antes de deep learning (ADR 0003).

Extrapolação por fluxo óptico (pySTEPS) fica de fora por ora: precisa de campo de chuva (radar/satélite) e o RRQPE
subestima ~90% (ADR 0009). Custo computacional: tudo roda em CPU local.

## Opções para o projeto (divisão temporal)
Episódios após o QC por ano: 2011–2019 = 55; 2020–2021 = 9; 2022–2026 = 28.

### Opção A — Períodos fixos
Treino 2011–2019 · validação 2020–2021 · **teste 2022–2026** (inclui 15/02 e 20/03/2022 e as estações GEO).
- **Prós:** simples; teste no futuro, com os eventos-chave. **Contras:** validação com só 9 episódios → escolha de
  limiares e hiperparâmetros instável.

### Opção B — Validação em blocos por estação chuvosa + teste intocado
Desenvolvimento em 2011–2021 com validação cruzada **"uma estação chuvosa (jul–jun) por vez"** (como o
"um ano por vez" de Mostajabi); **teste 2022–2026 usado uma única vez**, no fim de cada fase.
- **Prós:** usa os 64 episódios de desenvolvimento na validação; estimativa mais estável; segue a recomendação de
  Roberts et al. **Contras:** um pouco mais de código; treinar 11 vezes (trivial para baselines e GBM).

### Opção C — B + teste por estação "nova"
Igual a B, e também avaliar nas estações GEO (só existem desde 2021) como teste de **generalização para pontos sem histórico**.
- **Prós:** responde se o modelo serve para um pluviômetro novo. **Contras:** amostra pequena; pode ficar para depois.

## Recomendação (e por quê)
**Opção B**, com as métricas e a escada de baselines acima. Ela protege o teste (2022–2026 só é aberto ao fim de
cada fase), usa os poucos eventos raros com mais eficiência e segue o desenho que funcionou em Mostajabi et al.
A Opção C pode ser acrescentada depois sem mudar nada.

## Perguntas em aberto
1. Quantos alarmes falsos por estação chuvosa são aceitáveis para a Defesa Civil? (define o limiar de alerta)
2. Previsão por estação ou "alguma estação do 1º distrito ≥ L" (alerta regional)? *Eu infiro* que o regional é mais
   útil operacionalmente; dá para reportar os dois.
3. Passar de horário para 10–15 min em qual fase?

### Resposta à pergunta 1 (pesquisa complementar, 2026-12-01)
- **Não há número universal.** A teoria de decisão (modelo custo-perda; Richardson 2000) diz para alertar quando
  P ≥ C/L (custo de agir / perda evitada). [Roulston & Smith 2004](https://www.lse.ac.uk/CATS/Assets/PDFs/Publications/Papers/2004/61-BoyCriedWolf-2004-Roulston-Smith.pdf)
  mostram que, quando alarmes falsos reduzem a adesão do público ("efeito menino que gritou lobo"), o limiar ótimo fica **acima** de C/L.
- **A evidência do efeito "lobo" é mista.** [Sawada et al. 2022 (HESS)](https://hess.copernicus.org/articles/26/4265/2022/) relatam que ele é
  debatido, por falta de dados de campo. [Lim & Liu (NOAA)](https://repository.library.noaa.gov/view/noaa/52390/noaa_52390_DS1.pdf) encontram que
  a taxa real de alarmes falsos de cada condado não prevê a resposta da população. [LeClerc & Joslyn 2015](https://www.stat.berkeley.edu/~aldous/157/Papers/leclerk.pdf)
  mostram que **informar a probabilidade** melhora a adesão mais do que reduzir um pouco os alarmes falsos. *Só li resumos e trechos.*
- **O CEMADEN não publica uma taxa de alarmes falsos.** O [relatório TCG 2024](https://www.gov.br/cemaden/pt-br/acesso-a-informacao/institucional-1/termo-de-compromisso-de-gestao/relatorio_tcg_2024-1_250331_164909.pdf)
  traz só contagens: no RJ, 435 alertas e 264 ocorrências em 2024, sem pareamento alerta → ocorrência. Petrópolis liderou o país em ocorrências (44).
- **Decisão (ADR 0011):** reportar a curva completa de "episódios avisados × alarmes falsos por estação chuvosa".
  Para comparar modelos, usar provisoriamente o ponto de CSI máximo. O ponto operacional fica para depois, com a Defesa Civil.

## Referências (links)
Ver tabela acima e [referencias.bib](referencias.bib).
