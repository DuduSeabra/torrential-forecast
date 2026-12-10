# Nowcasting de chuvas torrenciais em Petrópolis/RJ

Previsão de curtíssimo prazo (0–3 h) de chuvas destrutivas em Petrópolis usando IA,
construída passo a passo e fundamentada em literatura científica recente.

## Roteiro
- [x] **Fase 0 — Fundação:** estrutura, skill de pesquisa, ambiente.
- [x] **Fase 1 — Estado da arte:** `docs/research/001-estado-da-arte-nowcasting.md` → ADR 0003 (previsão probabilística nos pluviômetros + satélite).
- [x] **Fase 2 — Entender o problema:** limiares (ADR 0004), três redes de pluviômetros (CEMADEN, CEMADEN-GEO, INEA — ADR 0005/0007),
  recorte no sul/1º distrito (ADR 0008), satélite GOES/GLM nos eventos de 2022 (ADR 0009), precursores na Baixada/Rio
  (ADR 0010), controle de qualidade e catálogo de episódios (ADR 0006, notebook 05). Pendente: auditoria com RainfallQC.
- [ ] **Fase 3 — Baselines e avaliação:** escada completa: baselines 1–3 (nb 06), logística (nb 07, modelo de referência), LightGBM (nb 08, não venceu). Satélite ABI banda 13 + GLM horário (nb 09, ADR 0013): não acrescentou à logística.
- [ ] **Fase 4 — Modelo de deep learning:** escolhido com base nas fases anteriores.

## Setup
```bash
uv sync            # cria .venv com as dependências
uv run jupyter lab
```

## Documentação
- [docs/research/](docs/research/) — pesquisas que fundamentam cada escolha
- [docs/decisoes/](docs/decisoes/) — decisões tomadas (ADRs)
