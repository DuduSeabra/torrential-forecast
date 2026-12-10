# Nowcasting de chuvas torrenciais em Petrópolis/RJ

Previsão de curtíssimo prazo (0–3 h) de chuvas destrutivas em Petrópolis usando IA,
construída passo a passo e fundamentada em literatura científica recente.

## Roteiro
- [x] **Fase 0 — Fundação:** estrutura, skill de pesquisa, ambiente.
- [x] **Fase 1 — Estado da arte:** `docs/research/001-estado-da-arte-nowcasting.md` → ADR 0003 (previsão probabilística nos pluviômetros + satélite).
- [x] **Fase 2 — Entender o problema:** limiares (ADR 0004), três redes de pluviômetros (CEMADEN, CEMADEN-GEO, INEA — ADR 0005/0007),
  recorte no sul/1º distrito (ADR 0008), satélite GOES/GLM nos eventos de 2022 (ADR 0009), precursores na Baixada/Rio
  (ADR 0010), controle de qualidade e catálogo de episódios (ADR 0006, notebook 05). Pendente: auditoria com RainfallQC.
- [x] **Fase 3 — Baselines e avaliação:** escada completa (nb 06–08), satélite horário (nb 09, não acrescentou), **teste final (nb 10)**: logística de referência avisa 55% dos episódios ≥ 40 mm antes, mas só 15% com ≥ 20 min (2 avisos/semana). Próximo: resolução de 15 min (pesquisa 011, ADR 0014; teste pseudo-prospectivo no verão 2026/27). Notebook 11: tabela de 15 min com QC; a janela móvel acha 119 episódios ≥ 40 mm contra 92 da hora cheia. Notebook 12: baselines em 15 min — com 2 avisos/semana, 43–48% dos episódios com ≥ 20 min (emissão horária do mesmo modelo: 32%); próximo: satélite em 15 min.
- [ ] **Fase 4 — Modelo de deep learning:** escolhido com base nas fases anteriores.

## Setup
```bash
uv sync            # cria .venv com as dependências
uv run jupyter lab
```

## Documentação
- [docs/research/](docs/research/) — pesquisas que fundamentam cada escolha
- [docs/decisoes/](docs/decisoes/) — decisões tomadas (ADRs)
