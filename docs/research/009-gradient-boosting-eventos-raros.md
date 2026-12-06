# 009 — Gradient boosting (LightGBM) para eventos raros: rebalancear, calibrar, regularizar
Data: 2026-12-03 · Status: decidido (ADR 0012)

## Pergunta
Como treinar o degrau 5 da escada (ADR 0011), um LightGBM com as mesmas variáveis da logística (notebook 07), para prever P(chuva ≥ 40 mm/h no sul em 1–3 h)? Os pontos em aberto são três:
- se vale rebalancear as classes;
- se é preciso calibrar as probabilidades depois do treino;
- como evitar que o modelo decore só ~80 episódios (~110 horas positivas em 10 anos hidrológicos).

## Por que importa para Petrópolis
- **Classe positiva raríssima:** ~0,14% das horas. Um GBM sem freio cria folhas que descrevem 1 ou 2 tempestades específicas, ou seja, decora.
- **Precisamos de probabilidades confiáveis**, não só de uma ordenação. O limiar de alerta é escolhido pela curva avisos × episódios avisados (ADR 0011). A Defesa Civil vai receber "probabilidade X%".
- **A logística mostrou que o modelo acha atalhos** (relógio disfarçado, indicador de faltante). Árvores são ainda melhores nisso, porque combinam variáveis.
- **Interações físicas plausíveis:** por exemplo, "vento de sul só importa com ar úmido", ou "K alto à noite ≠ K alto à tarde". A logística não as capta. É isso que o degrau 5 testa.

### Conceitos rápidos
- **Gradient boosting:** soma de muitas árvores pequenas. Cada árvore corrige o erro das anteriores. O LightGBM cresce as árvores "pela folha mais promissora" (leaf-wise).
- **Rebalancear:** dar mais peso aos positivos (`scale_pos_weight`, `is_unbalance`) ou reamostrar (SMOTE, subamostragem). Isso muda a taxa de eventos que o modelo "acredita" existir.
- **Calibrar depois:** ajustar uma função monotônica que corrige as probabilidades, usando dados que o modelo não viu.
  - **Platt:** uma sigmoide com 2 parâmetros.
  - **Isotônica:** uma escada livre.

## Fontes analisadas
| Ref | Ano | Venue | Dados | Método | Resultado principal | Limitações | Relevância | Lido? |
|---|---|---|---|---|---|---|---|---|
| [Leinonen et al.](https://nhess.copernicus.org/articles/22/577/2022/) | 2022 | NHESS | ~88 mil amostras de células de tempestade, NE dos EUA, abr–set 2020: radar, GOES-16 ABI/GLM, ECMWF, relevo | **LightGBM**; entropia cruzada (alvos binários); early stopping na validação; busca manual de hiperparâmetros ("pouco sensível numa faixa razoável") | Raio em 0–30 min: erro 8,1% vs climatologia 40,7%. Radar é o mais importante. Sem rebalanceamento. Divisão em **blocos de dia inteiro** porque "amostrar aleatoriamente levava a overfitting". Importância por *gain* alerta: variáveis correlacionadas "dividem o ganho", e a importância "só vale para aquela combinação de preditores". Por isso usam **estudos de exclusão** | Sem calibração nem Brier; hiperparâmetros não reportados; uma temporada | **alta** | parcial (até a seção 4.3) |
| [Mostajabi et al.](https://doi.org/10.1038/s41612-019-0098-0) (pesquisa 008) | 2019 | npj Clim Atmos Sci | Estações meteorológicas suíças (pressão, temperatura, umidade, vento) | XGBoost; validação "um ano por vez" | ML vence persistência e limiar de CAPE em 0–30 min | Raio, não chuva | alta | sim |
| [van den Goorbergh et al.](https://academic.oup.com/jamia/article/29/9/1525/6605096) | 2022 | JAMIA | Caso real (n = 3369) + simulação (24 cenários × 2000 repetições) | Logística com subamostragem, sobreamostragem ou SMOTE vs sem correção | Correção **não aumentou a AUC** e **estragou a calibração**: intercepto de 0,06 (sem correção) para −1,32 a −1,50 (superestima o risco). "O desbalanceamento não é um problema em si; corrigi-lo pode até piorar o modelo" | Logística, área clínica | **alta** (método) | parcial |
| [Andersen et al.](https://arxiv.org/abs/2603.00208) | 2026 | arXiv (preprint) | 10 bases clínicas, 605 mil pacientes; várias famílias de modelos | ROS, RUS, SMOTE 1:1 | AUC igual ou pior (−0,002 a −0,01); **Brier piora** (+0,029 a +0,080); calibração com "desvios marcados" | Não confirmei se há GBM entre os modelos; preprint | média | só resumo |
| [LightGBM — Parameters / Tuning](https://lightgbm.readthedocs.io/en/latest/Parameters-Tuning.html) | — | documentação | — | — | Contra overfitting: `num_leaves` pequeno, `min_data_in_leaf` / `min_sum_hessian_in_leaf`, bagging, `feature_fraction`, `lambda_l1/l2`, `path_smooth` ("ajuda a evitar overfitting em folhas com poucas amostras"). Sobre `is_unbalance` / `scale_pos_weight`: "resultam em estimativas ruins das probabilidades individuais". Oferece `monotone_constraints` | — | alta (prática) | sim |
| [scikit-learn — Calibração](https://scikit-learn.org/stable/modules/calibration.html) (cita Niculescu-Mizil & Caruana 2005) | — | documentação | — | Platt × isotônica | O calibrador deve ser ajustado em dados **independentes** do treino. A isotônica "é mais propensa a overfitting, sobretudo com poucos dados" e só se iguala ou supera a Platt com mais de ~1000 amostras. Platt é melhor com poucas amostras | Nossas ~110 horas positivas são poucas para a isotônica | alta (prática) | sim |
| Pesquisa [001](001-estado-da-arte-nowcasting.md): Cereto et al., SINAGEO 2025 | 2025 | SINAGEO | Pluviômetros CEMADEN em Petrópolis | ML | Modelo de uma estação generaliza mal | — | média | ver 001 |

## O que a literatura converge / onde diverge
**Converge:**
1. **Não rebalancear quando se quer probabilidade.** Rebalancear não melhora a ordenação (AUC) e quebra a calibração (van den Goorbergh 2022; Andersen 2026). A própria documentação do LightGBM avisa isso sobre `is_unbalance` e `scale_pos_weight`. Os dois estudos de GBM em nowcasting (Leinonen, Mostajabi) usaram entropia cruzada, sem rebalancear.
2. **Validação em blocos de tempo**, também para o early stopping (Leinonen).
3. **Contra overfitting com poucos dados:** árvores pequenas, folhas com muitos exemplos, subamostragem de linhas e colunas, suavização. Com poucos positivos, calibrar com Platt e não com a isotônica.
4. **Importância de variáveis em árvores engana quando há correlação.** É melhor confirmar com **exclusão de grupos de variáveis** (Leinonen).

**Diverge ou não encontrado:**
- Não achei estudo de GBM com **apenas estações** para chuva torrencial em 0–3 h. Mostajabi é o mais próximo, mas trata de raio.
- Não achei uso de **restrições monotônicas** em meteorologia (só documentação). *Eu infiro* que fazem sentido aqui: com poucos positivos, impedir "mais água precipitável → menos chuva" evita que o modelo aprenda ruído. Mas é hipótese a testar.

## Desenho comum às opções
- **Mesmas variáveis da logística** (chuva + ambiente em anomalia, sem hora do dia — ADR 0009). Comparação justa: o que o GBM ganhar vem de não-linearidade e interações, não de dado novo.
- **Entropia cruzada (`objective=binary`)** sem rebalancear.
- **Mesma validação "um ano hidrológico por vez".** Dentro de cada treino, o **último ano** vira validação interna para o early stopping (número de árvores). O ano de fora nunca é usado para escolher nada.
- **Teste do relógio repetido com o GBM.** Árvores podem reconstruir a hora combinando variáveis melhor que a logística.
- **Interpretação:** valores SHAP, que o LightGBM calcula nativamente com `pred_contrib=True`, sem dependência nova. Mais **exclusão de grupos** (sem sondagem, sem INMET, sem chuva).
- **Custo:** ~80 mil linhas × 11 variáveis. Minutos na CPU local; não precisa de Colab.

## Opções para o projeto

### Opção A — LightGBM conservador, sem rebalancear
Árvores rasas (`num_leaves` 4–15), `min_data_in_leaf` alto (centenas), `learning_rate` ~0,03, bagging e `feature_fraction` ~0,8, `path_smooth` > 0. Uma grade **pequena** (2–3 valores de `num_leaves` × `min_data_in_leaf`). Calibração Platt só se o diagrama de confiabilidade mostrar desvio sistemático, ajustada de forma aninhada.
- **Prós:** segue a literatura convergente; poucas escolhas, portanto menos risco de "ajustar até ficar bom" na validação; probabilidades diretas.
- **Contras:** pode sair conservador demais e não achar interações raras.

### Opção B — LightGBM com rebalanceamento + calibração depois
`scale_pos_weight` (ou focal loss) para o modelo "prestar atenção" nos positivos, seguido de recalibração Platt ou isotônica.
- **Prós:** prática comum em tutoriais e competições; pode separar melhor em alguns casos.
- **Contras:**
  - a literatura de risco não mostra ganho de ordenação e mostra calibração pior;
  - a recalibração precisa de dados independentes, e temos ~110 horas positivas;
  - a isotônica com tão poucos dados tende a overfitting;
  - mais escolhas → mais risco de superestimar o desempenho.

### Opção C — A + restrições monotônicas físicas (como variante)
Igual a A, e também treinar uma versão em que o modelo é **obrigado** a respeitar direções físicas conhecidas: mais chuva recente, água precipitável, K, TT ou vento de sul → mais chance; pressão mais baixa → mais chance. As interações continuam livres.
- **Prós:** protege contra padrões espúrios com poucos positivos; o modelo fica mais fácil de explicar à Defesa Civil.
- **Contras:** sem evidência publicada em meteorologia; se alguma relação real não for monotônica, o modelo é impedido de vê-la. Por exemplo, umidade, que teve sinais opostos entre Xerém e Vila Militar.

## Recomendação (e por quê)
**Opção A, com C como variante comparada na mesma rodada** (custo extra de minutos).
- A segue o que a literatura converge: sem rebalancear, árvores pequenas e validação em blocos.
- C responde uma pergunta útil: as interações que o GBM acha são física ou ruído?
- B fica de fora: com tão poucos positivos, a etapa extra de recalibração é a mais frágil, e a literatura não promete ganho.
- O GBM só "sobe de degrau" se vencer a logística na régua do ADR 0011 (com 2 avisos/semana: mais de 55% avisados antes, mais de 43% com ≥ 20 min). Se empatar, a logística fica como modelo de referência, porque é mais simples e explicável.

## Perguntas em aberto
1. Se o GBM empatar com a logística, aceitamos a logística como "modelo atual" e partimos para dado novo (satélite ABI/GLM, que sabemos dar 7–45 min de aviso — ADR 0009)?
2. Vale incluir agora variáveis que só uma árvore aproveita, como tendências (Δ de pressão ou umidade em 3 h)? *Eu sugiro* não: mudar variáveis e modelo ao mesmo tempo confunde a comparação.

## Referências (links)
Ver tabela acima e [referencias.bib](referencias.bib).
