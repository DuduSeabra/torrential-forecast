# 0012 — Degrau 5: LightGBM conservador + variante com restrições físicas

Data: 2026-12-06 · Status: aceita · Pesquisa: [009](../research/009-gradient-boosting-eventos-raros.md) (Opção A + C)

## Decisão
1. **LightGBM conservador (Opção A).**
   - **Objetivo e classes:** `objective=binary` (entropia cruzada), **sem rebalancear** classes.
   - **Árvores e regularização:** rasas (`num_leaves` pequeno), `min_data_in_leaf` alto, `learning_rate` ~0,03, bagging, `feature_fraction` e `path_smooth`.
   - **Busca de hiperparâmetros:** grade pequena, com todas as configurações reportadas, não só a melhor.
   - **Early stopping:** no **último ano hidrológico do treino** de cada fold. O ano deixado de fora nunca escolhe nada.
   - **Variáveis:** as mesmas da logística (chuva + ambiente em anomalia, sem hora do dia, sem indicadores de faltante).
2. **Variante com restrições monotônicas (Opção C)**, rodando junto:
   - **Crescentes:** chuva recente (sul e Raiz), K, TT, água precipitável, anomalia de vento de sul.
   - **Decrescente:** anomalia de pressão.
   - **Livres:** as umidades, que tiveram sinais opostos entre Xerém e Vila Militar no notebook 07.
3. **Controles:**
   - teste do relógio disfarçado repetido com o GBM;
   - SHAP nativo (`pred_contrib`);
   - exclusão de grupos de variáveis.
4. **Calibração:** Platt (aninhada) só se a confiabilidade mostrar desvio sistemático. Nada de isotônica.
5. **Regra de subida de degrau:** o GBM só substitui a logística se vencer a régua do ADR 0011.
   - Com 2 avisos/semana no verão: mais de 55% dos episódios avisados antes e mais de 43% com ≥ 20 min.
   - **Se empatar,** a logística fica como modelo de referência, e o próximo passo é **dado novo**: satélite ABI/GLM, ADR 0009.

## Não escolhido
Rebalanceamento (`scale_pos_weight`, `is_unbalance`, SMOTE, focal loss) com recalibração posterior (Opção B). A literatura não mostra ganho de ordenação e mostra calibração pior, e há poucos positivos para recalibrar.

## Resultado (2026-12-06) — [notebook 08](../../notebooks/08_lightgbm.ipynb)
| Modelo (≥ 40 mm) | PR-AUC h = 1 / 2 / 3 | 2 avisos/semana: antes / ≥ 20 min / falsos por ano |
|---|---|---|
| **Logística (degrau 4)** | **0,073 / 0,044 / 0,055** | **55% / 43% / 54** |
| LightGBM (8 folhas, min 200) | 0,055 / 0,038 / 0,053 | 52% / 42% / 51 |
| LightGBM monotônico (8 folhas, min 1000) | 0,060 / 0,038 / 0,044 | 52% / 44% / 52 |

- **O LightGBM não vence a logística, que continua como modelo de referência.** A grade é plana: 12 configurações entre 0,042 e 0,049 de PR-AUC média.
- **As árvores reconstroem a hora do dia** (AUC 0,82) a partir da dispersão das anomalias de umidade, que é pequena à noite, com o ar saturado.
  - Isso só ajudaria o LightGBM, e mesmo assim ele perdeu.
  - **Para modelos não lineares futuros:** usar anomalia padronizada (z-score da mesma hora) e repetir o teste do relógio.
- **Próximo passo:** dado novo, satélite ABI/GLM (ADR 0009), com a logística como régua.
