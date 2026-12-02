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
- **Fronteira do teste:** as temporadas vão de julho a junho. Por isso o teste começa em **2021-07-01** (temporada 2021/22, com 15/02 e 20/03/2022) e não em 01/01/2022. O desenvolvimento cobre as temporadas 2011/12 a 2020/21, com 10 folds.
- **Alvo regional:** só vale nas horas com ≥ 5 estações do sul com dado. A rede cresce com o tempo (~9 estações em 2012, ~17 em 2022), e a taxa de eventos cresce com ela. É preciso levar isso em conta na calibração do teste.
- **Referência operacional (relato do usuário):** em Petrópolis, a Defesa Civil manda ~4 SMS por semana no verão, ≈ 80 por temporada, e muita gente passa a ignorá-los. Um alerta útil precisa avisar a maior parte dos episódios com **bem menos** mensagens que isso (Roulston & Smith 2004).

## Resultado dos degraus 1–3 — [notebook 06](../../notebooks/06_baselines_avaliacao.ipynb)
Avaliação OOF, ≥ 40 mm, alerta regional, combinando h = 1–3 h:

| Baseline | Avisos/temporada | Avisados antes | Com ≥ 20 min garantidos | Alarmes falsos/temporada |
|---|---|---|---|---|
| Climatologia | ~150 | 53% | 43% | ~147 |
| Persistência | ~61 | 47% | 30% | ~53 |
| Persistência + Raiz da Serra | ~60 | 48% | 39% | ~53 |

- A persistência tem habilidade em h = 1 h (PR-AUC 0,05 contra taxa 0,0014; BSS > 0). No limiar de CSI máximo, porém, avisa quase só com a chuva já caindo.
- **Régua para os degraus 4–5:** com ≤ 60 avisos por temporada, mais de 48% dos episódios avisados antes e mais de 39% com ≥ 20 min, com menos alarmes falsos.
