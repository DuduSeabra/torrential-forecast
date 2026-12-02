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
