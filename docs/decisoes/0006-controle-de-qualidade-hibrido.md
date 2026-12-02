# 0006 — Controle de qualidade híbrido (QC próprio + auditoria com RainfallQC)

Data: 2026-11-22 · Status: aceita · Pesquisa: [004](../research/004-controle-de-qualidade-pluviometros.md) (Opção C)

## Decisão
- **QC oficial do projeto:** implementação própria em `src/petropolis_nowcast/qc.py`, com checagens
  pequenas e documentadas: estrutura (duplicatas, frequência, lacunas) → limites físicos →
  repetições → zeros falsos por vizinhos → picos isolados por vizinhos → revisão manual de todo valor ≥40 mm/h.
- **Auditoria:** RainfallQC (UKCEH, GPLv3) roda em paralelo, com limiares adaptados; discordâncias são investigadas.
  Usado apenas como ferramenta de análise, sem incorporar seu código ao projeto.

## Regras fixas
1. Dados brutos nunca são alterados; o QC adiciona `qc_flag` (motivo) a cada observação.
2. Valores altos nunca são removidos automaticamente — só após revisão com estações vizinhas.
3. Os eventos de 15/02/2022 e 20/03/2022 (e 11/01/2011, se houver dado) são testes obrigatórios:
   o QC não pode marcá-los como inválidos.
4. Limiares calibrados com dados de Petrópolis (EDA), não importados de outros climas.

## Consequências
- As checagens só serão escritas depois que a EDA revelar o formato, a resolução e os erros reais dos dados.

## Implementação e auditoria (2026-12-01)
- **QC implementado** em `src/petropolis_nowcast/qc.py` ([notebook 05](../../notebooks/05_controle_de_qualidade.ipynb)): flags por
  vizinhas de qualquer rede a até 6 km — `zero_falso`, `pico_isolado` (absoluto e relativo), `subcaptacao_mes`,
  `repeticao` (com vizinhas secas), `negativo`; informativas `sem_vizinhas` e `revisar`. 7,7% das horas com dado
  invalidadas; teste dos eventos de 2022 sem falhas; catálogo do sul: 95 → 92 episódios.
- **Auditoria com RainfallQC v1.1.2** (`scripts/auditoria_rainfallqc.py`, fora das dependências do projeto):
  - *Subcaptação mensal* (QC20 vs `subcaptacao_mes`): 394 meses-estação marcados por ele, 408 por nós, 233 em comum.
    As diferenças são sobretudo meses secos (abr–out), que excluímos de propósito (exigimos ≥ 50 mm/mês nas vizinhas).
  - *Picos* (QC17 vs `pico_isolado`): sem sobreposição — métodos complementares. O RainfallQC marca dias inteiros
    mais molhados que as vizinhas (68 dias-estação, quase todos no norte) e **não** pega picos absurdos de uma hora
    (ex.: 986,8 mm/h no INEA Independência), que o nosso pega. No sul (alvo, ADR 0008) só marcou 4 dias no INEA Itamarati.
  - Nenhuma marcação do RainfallQC nos eventos de 2022.
  - **Decisão:** manter o QC do projeto como está; os dias marcados só pelo RainfallQC (norte) ficam para revisão
    se o norte entrar no escopo. QC19 (períodos secos) e QC15 (repetições) não foram rodados nesta auditoria.
