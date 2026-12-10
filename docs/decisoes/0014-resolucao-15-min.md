# 0014 — Resolução de 15 min: alvo em janela móvel, QC sub-horário e teste pseudo-prospectivo 2026/27

Data: 2026-12-09 · Status: aceita · Pesquisa: [011](../research/011-resolucao-sub-horaria.md) (D1-A, D2-A, D3, D4, D5, D6-A)

## Contexto
No teste final da Fase 3 (notebook 10, ADR 0011), a logística de referência avisou 55% dos episódios ≥ 40 mm antes do início. Só 15% deles tiveram ≥ 20 min de antecedência garantida.

A tabela horária limita isso de três formas:
- o modelo só emite aviso de hora em hora;
- o início do evento só é conhecido com precisão de 1 h;
- a hora cheia fixa perde episódios.

Uma inspeção nos postos INEA do sul (pesquisa 011) mostrou:
- **episódios ≥ 40 mm:** a janela móvel de 60 min encontra 193, contra 151 da hora fixa; 47 aparecem só na janela móvel;
- **quando as duas definições pegam o mesmo episódio**, a hora fixa o vê 0–45 min depois (mediana de 15 min).

## Decisão
1. **Alvo (D1-A).**
   - Acumulado em **janela móvel de 60 min ≥ 40 mm** (e ≥ 20 mm, que continua sendo o limiar de seleção), avaliado a cada 15 min.
   - O limiar continua o do ADR 0004. A agregação regional segue o ADR 0011: máximo sobre as estações do sul, valendo só com ≥ 5 estações reportando.
   - Os resultados da Fase 3 **não são diretamente comparáveis**, porque o alvo mudou. Os baselines são refeitos.
2. **Grade (D2-A).**
   - Grade comum de 15 min, com rótulo no fim do bloco e horário em UTC.
   - INEA: usado como vem.
   - CEMADEN: o registro de 10 min que cruza a fronteira de um bloco é repartido proporcionalmente ao tempo.
   - Sem registro fora de lacuna = 0 mm, como em `agregar`.
3. **Controle de qualidade (D3).**
   - Primeira camada: herdar as flags horárias do ADR 0006. Hora suspeita invalida os 4 blocos de 15 min dela.
   - Segunda camada: checagens novas em 15 min:
     - limite físico por bloco, calibrado nos casos confirmados (ex.: 15/02/2022);
     - pico isolado, com vizinhos a ≤ 5 km secos e sem chuva nos blocos adjacentes.
   - RainfallQC sub-horário rodado como auditoria.
4. **Antecedência (D4).**
   - Início do episódio = primeiro bloco em que o acumulado móvel cruza o limiar.
   - Antecedência = início − primeiro aviso do grupo, em minutos.
   - Aviso no mesmo bloco ou depois, ou ausência de aviso = 0 min (prática do NWS).
   - Métricas reportadas:
     - % avisados antes;
     - % com ≥ 20 e ≥ 40 min;
     - mediana da antecedência entre todos os episódios.
   - O orçamento continua em avisos por semana em nov–mar, com avisos fundidos em 3 h (ADR 0011).
5. **Baselines e frequência (D5).**
   - Escada refeita no novo alvo:
     - climatologia;
     - persistência do acumulado móvel;
     - taxa de aumento (acumulado em 15 e 30 min);
     - logística de referência com variáveis de 15 min;
     - LightGBM.
   - O modelo roda a cada 15 min.
   - O satélite (ABI + GLM, recortes já baixados) é reavaliado em 15 min só depois dos baselines.
6. **Avaliação (D6-A): congelar e esperar.**
   - O desenvolvimento usa **todos os dados até 2026-11-21**, com validação cruzada por temporada (ano hidrológico).
   - O período 1–21/11/2026 entrou no teste do notebook 10, que não tinha data final. Por isso ele fica no desenvolvimento.
   - **Antes de baixar qualquer dado posterior**, código, modelo e limiares são congelados num commit com tag.
   - Em abril/2027, baixar **2026-11-22 → 2027-03-31** e avaliar **uma única vez**.

## Consequências
- Ganho "mecânico" esperado: ~25% mais episódios capturados no alvo e cerca de 15 min de antecedência na mediana. Ganho preditivo: incerto.
- A tabela fica ~4× maior que a horária e ainda roda em CPU local.
- O teste prospectivo tem uma temporada só, e a variação entre temporadas é grande. Provavelmente serão necessários 2–3 verões para ter intervalos de confiança úteis.
- O tempo real ("shadow mode", D6-B) fica para depois, se o modelo de 15 min for promissor. Só ele mede a latência real dos dados.

## Próximos passos
1. Notebook 11: tabela de 15 min com QC e catálogo de episódios em janela móvel, comparado ao catálogo horário.
2. Notebook 12: baselines em 15 min.
3. Satélite em 15 min.
4. Congelamento (tag) e espera do teste de abril/2027.
