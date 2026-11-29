# 0007 — Completar o CEMADEN e adicionar a rede telemétrica do INEA

Data: 2026-11-24 · Status: aceita · Pesquisa: [005](../research/005-fontes-complementares-cemaden.md) (Opções A + B)

## Contexto
A EDA (notebook 01) mostrou falhas do CEMADEN justamente no evento de 15/02/2022: Alto da Serra sem
registro, possível zero falso no Morin, além de picos espúrios e queda de eventos após 2019.
A pesquisa 005 mostrou que o maior problema é cobertura: os maiores valores do evento vieram de
estações que não temos (São Sebastião GEO, Alto da Serra do INEA).

## Decisão
- **A — Completar o CEMADEN:** novo pedido no PED com os códigos que faltam (330390601A, 603, 604,
  610, 616, 621, 625) e as estações GEO de Petrópolis.
  *Atualização (2026-11-24):* o PED não oferece os códigos que faltam — os pluviométricos de
  Petrópolis disponíveis são exatamente os 21 já baixados. Agrometeorológica e hidrológica: nenhuma
  estação em Petrópolis. **Geotécnica: baixada** — 7 estações (330390601G–607G),
  todas no 1º distrito, dados desde nov/2021, em `data/raw/cemaden_geo/`. Os totais de 15/02/2022
  batem com o relatório da Defesa Civil (São Sebastião GEO 259,8 mm; Dr. Thouzet GEO 220,6;
  Quitandinha GEO 142,6).
- **B — Adicionar o INEA:** baixar da pasta pública as estações telemétricas de Petrópolis
  (15 min, 2008–), preferindo "dados verificados". Uso: (1) vizinhos independentes no QC;
  (2) estações extras de alvo/entrada após harmonizar resolução (15 → 30/60 min) e fuso
  (local até 2014, UTC a partir de 2015).
- **Próximo passo depois de A + B:** teste exploratório com GOES (ABI) + GLM apenas nos eventos de
  15/02 e 20/03/2022, para ver o que o satélite mostra sobre Morin e Alto da Serra.
  Precede uma pesquisa curta (canais, recorte, download).
- **C (CEMADEN RJ, COPPE/UFRJ, Defesa Civil):** pedido em paralelo, sem bloquear o projeto.
  *Atualização (2026-11-28):* **adiado.** O radar banda X do Morin tem histórico de ~1 estação chuvosa
  (pouco para treino) e o acesso é incerto e lento. Seu valor real é **em tempo real, na fase de operação**
  (modelo rodando e emitindo alertas) — retomar o pedido (Defesa Civil de Petrópolis + Sedec-RJ) quando o
  projeto chegar lá.
- **D (satélite como substituto do pluviômetro/alvo):** rejeitada — subestima extremos (~90% em 2022).

## Consequências
- O QC (ADR 0006) só será escrito depois de carregar as duas redes, já usando INEA como vizinho.
- A comparação sul × norte e a análise da queda pós-2019 serão refeitas com as duas redes.
- Dados INEA ficam em `data/raw/inea/` (fora do git).
