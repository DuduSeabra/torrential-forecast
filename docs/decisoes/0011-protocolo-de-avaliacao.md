# 0011 — Protocolo de avaliação e escada de baselines (Fase 3)

Data: 2026-12-01 · Status: aceita · Pesquisa: [008](../research/008-avaliacao-e-baselines.md) (Opção B)

## Decisão
1. **Divisão temporal (Opção B):**
   - **Desenvolvimento 2011–2021:** validação cruzada **"uma estação chuvosa (jul–jun) por vez"**.
   - **Teste 2022–2026:** fica intocado e só é aberto no fim de cada fase. Inclui 15/02 e 20/03/2022 e as estações GEO.
   - Nunca sortear horas para treino e teste.
2. **Alvo principal = alerta regional:** "alguma estação do sul / 1º distrito (ADR 0008) terá chuva ≥ L na hora `t+h`".
   - L = 10/20/40 mm; h = 1–3 h; chuva após o QC (ADR 0006).
   - A previsão por estação é reportada como complemento.
3. **Métricas (relatório padrão):**
   - **Probabilidade:** Brier e BSS em relação à climatologia; diagrama de confiabilidade; PR-AUC.
   - **Alerta:** POD, FAR, CSI, viés de frequência e SEDI.
   - **Por evento (estilo NWS):** antecedência, % de episódios com antecedência ≥ 20 e ≥ 30 min, e alarmes falsos por estação chuvosa.
   - **Estratificação:** por limiar, antecedência e período do dia.
4. **Escada de baselines.** Cada degrau precisa vencer o anterior:
   1. climatologia (mês × hora local);
   2. persistência local;
   3. persistência espacial (sul + Raiz da Serra);
   4. regressão logística com precursores (ADR 0010);
   5. LightGBM.
5. **Limiar de alerta — sem número fixo por enquanto.**
   - A literatura não traz um número universal de alarmes falsos aceitáveis.
   - O CEMADEN não publica uma taxa de alarmes falsos. No relatório do TCG 2024 só aparecem as contagens de alertas e de ocorrências.
   - Por isso, todo modelo é reportado pela **curva de compromisso**: % de episódios avisados com ≥ 20/30 min **×** alarmes falsos por estação chuvosa. São destacados os pontos de 5, 10 e 20 alarmes falsos por estação.
   - **Ponto provisório para comparar modelos:** o limiar que maximiza o CSI na validação, como em Mostajabi et al. 2019.
   - O ponto operacional será escolhido depois, de preferência com a Defesa Civil. Duas referências para essa escolha:
     - **custo-perda:** alertar quando P ≥ C/L (Richardson 2000);
     - Roulston & Smith (2004): se o excesso de alarmes reduz a adesão do público, o limiar ótimo fica **acima** de C/L.

## Consequências
- O teste 2022–2026 só é usado uma vez por fase. Ajustes feitos depois de olhar o teste precisam ser registrados.
- A Opção C (estações GEO como "estação nova") pode ser acrescentada depois sem mudar esta divisão.

## Ajustes na implementação (2026-12-01)
- **Fronteira do teste:** os blocos são **anos hidrológicos jul–jun**. A estação chuvosa é nov–mar; o corte em julho, meio da estação seca, mantém cada verão inteiro num único bloco. Por isso o teste começa em **2021-07-01** (temporada 2021/22, com 15/02 e 20/03/2022) e não em 01/01/2022. O desenvolvimento cobre as temporadas 2011/12 a 2020/21, com 10 folds.
- **Alvo regional:** só vale nas horas com ≥ 5 estações do sul com dado. A rede cresce com o tempo (~9 estações em 2012, ~17 em 2022), e a taxa de eventos cresce com ela. É preciso levar isso em conta na calibração do teste.
- **Referência operacional (relato do usuário):** em Petrópolis, a Defesa Civil manda ~4 SMS por semana no verão, ≈ 80 por temporada, e muita gente passa a ignorá-los. Um alerta útil precisa avisar a maior parte dos episódios com **bem menos** mensagens que isso (Roulston & Smith 2004).

## Resultado dos degraus 1–3 — [notebook 06](../../notebooks/06_baselines_avaliacao.ipynb)
Avaliação OOF, ≥ 40 mm, alerta regional, combinando h = 1–3 h:

| Baseline | Avisos/semana no verão | Avisados antes | Com ≥ 20 min garantidos | Alarmes falsos/ano |
|---|---|---|---|---|
| Climatologia | ~7 | 53% | 43% | ~147 |
| Persistência | ~2,0 | 47% | 30% | ~53 |
| Persistência + Raiz da Serra | ~1,9 | 48% | 39% | ~53 |

- A persistência tem habilidade em h = 1 h (PR-AUC 0,05 contra taxa 0,0014; BSS > 0). No limiar de CSI máximo, porém, avisa quase só com a chuva já caindo.
- **Régua para os degraus 4–5:** com ~2 avisos por semana no verão (metade do ritmo atual de SMS), mais de 48% dos episódios avisados antes e mais de 39% com ≥ 20 min, com menos alarmes falsos.

## Resultado do degrau 4 (regressão logística) — [notebook 07](../../notebooks/07_logistica_precursores.ipynb)
**Correções antes do resultado final.** A 1ª versão tinha dois atalhos:
1. **Relógio disfarçado.** Umidade, pressão e vento crus carregam o ciclo diário: com eles, uma logística adivinhava "é tarde?" com AUC 0,84.
   - Agora entram como **anomalia em relação à mesma hora do dia nos 30 dias anteriores**. A hora só serve para calcular a média de referência e nunca entra no modelo (ADR 0009).
   - Depois disso a AUC cai para 0,61. O resíduo vem da troca 00/12 UTC da sondagem e fica documentado.
2. **Indicadores de "sem dado"** aprendiam artefatos do registro, como os buracos da Raiz da Serra coincidindo com anos de muitos episódios. Foram removidos; faltantes = mediana do treino.

Resultado final, ≥ 40 mm, mesmo orçamento de mensagens:

| Modelo | 2 avisos/semana no verão: antes / ≥ 20 min / falsos por ano | 4 avisos/semana: antes / ≥ 20 min |
|---|---|---|
| Persistência + Raiz (degrau 3) | 49% / 40% / 56 | 78% / 64% |
| Logística só com chuva | 56% / 40% / 56 | 81% / 67% |
| **Logística chuva + ambiente (degrau 4)** | **55% / 43% / 54** | **86% / 75%** |

- O ganho do ambiente é **modesto e real**: PR-AUC em h = 2–3 h de 0,021–0,037 para 0,044–0,055.
- O ganho se concentra nos **episódios noturnos e matinais**: avisados antes de 47% para 74%, com ≥ 20 min de 32% para 58% (19 episódios).
- Para ≥ 20 mm, o ambiente não acrescenta.
- **Régua para o degrau 5:** com 2 avisos por semana, mais de 55% antes e mais de 43% com ≥ 20 min; com 4 por semana, mais de 86% e mais de 75%.

## Teste final da Fase 3 (aberto em 2026-12-09, a pedido do usuário) — [notebook 10](../../notebooks/10_teste_final_fase3.ipynb)
**Como foi feito:** modelos e limiares de alerta escolhidos só no desenvolvimento e aplicados sem mudança. 33 episódios ≥ 40 mm (jul/2021–nov/2026).

| Logística de referência, ≥ 40 mm | Desenvolvimento | Teste |
|---|---|---|
| Avisos/semana no verão (limiar "2/semana") | 2 | 2,0 |
| Avisados antes | 55% | 55% |
| Com ≥ 20 min garantidos | 43% | **15%** |
| Alarmes falsos / temporada | ~54 | 57 |
| PR-AUC h = 1 / 2 / 3 | 0,073 / 0,044 / 0,055 | 0,099 / **0,016 / 0,008** |

**Conclusões:**
- **A habilidade real se concentra em h = 1 h**: chuva que já começou e vai se intensificar. A antecedência ≥ 20 min caiu de 43% para 15%.
- 15/02 e 20/03/2022 foram avisados na hora imediatamente anterior, com 0 min garantidos.
- **A sondagem do Galeão não generalizou.** Nas horas com sondagem, a referência ficou pior que a logística só com chuva. O ganho do ambiente no notebook 07 era, em parte, otimismo de seleção.
- A logística continua sendo o melhor degrau: 55% avisados antes, contra 52% da só-chuva, 39% do LightGBM e 27% da persistência + Raiz.

**Consequências:**
- **Este teste está usado.** O verão 2026/27 (dez/2026–mar/2027), que ainda não aconteceu, é o candidato a teste prospectivo da próxima fase.
- **Próxima direção (decisão do usuário, 2026-12-09):** passar para resolução de 15 min (pesquisa 011).
