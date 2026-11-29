# 0010 — Testar precursores na Baixada/Rio antes de usá-los no modelo

Data: 2026-11-29 · Status: aceita · Pesquisa: [007](../research/007-precursores-baixada-rio.md) (Opção B)

## Decisão
Testar, nos **95 episódios torrenciais do sul** (≥40 mm/h confirmados por vizinha, 2011–2026) contra **dias de
controle** (nov–mar, úmidos, sem chuva forte no sul), se estes sinais abaixo da serra os antecedem:
1. **Vento e umidade à superfície (horários)** — INMET automáticas: **A603 Xerém** (pé da serra), **A610 Pico do
   Couto** (crista), **A652 Forte de Copacabana** (litoral); úteis: A621 Vila Militar, A627 Niterói; opcional:
   A618 Teresópolis. Download: zips anuais "AUTOMÁTICA" 2011–2026 do portal do INMET (pelo navegador) em `data/raw/inmet/`.
2. **Perfil vertical e instabilidade** — sondagens do Galeão (IGRA2/NOAA, `BRM00083746`, 00/12 UTC).
3. **Chuva/raios/topos frios abaixo da serra** — INEA (Raiz da Serra e Baixada, Drive público), CEMADEN
   (municípios da Baixada, se necessário) e GOES GLM/ABI num recorte maior (episódios 2018+).

**Regra:** só entra como variável do modelo o precursor que aparecer com frequência antes dos episódios e
raramente nos controles, com antecedência útil (20–30 min ou mais — ADR 0009).

## Não escolhido por ora
Alerta Rio (15 min) e ERA5 — retomar se o teste mostrar relação e faltar resolução.

## Resultado (2026-11-29) — [notebook 04](../../notebooks/04_precursores_baixada.ipynb), 95 episódios × 466 controles
| Sinal | Antecedência | Efeito | AUC | Situação |
|---|---|---|---|---|
| Índice K (sondagem Galeão) | 6–12 h (sondagem anterior) | 34,6 vs 27,7 | 0,81 | **candidato** |
| Água precipitável (sondagem) | 6–12 h | 51 vs 39 mm | 0,80 | **candidato** |
| Índice TT (sondagem) | 6–12 h | 45,5 vs 42,8 | 0,73 | **candidato** |
| Pressão A652 Copacabana | o dia todo | ~2 hPa mais baixa | ~0,69 (inverso) | **candidato** — remover efeito sazonal antes |
| Umidade A603 Xerém / A621 Vila Militar | ~5–6 h | ar não seca à tarde (~70 vs ~63%) | 0,61–0,70 perto do início | **candidato** |
| Vento de sul A652 Copacabana | ~2–3 h | ~1,3 vs 0,7 m/s | 0,57–0,64 | **candidato** |
| Chuva INEA Raiz da Serra | mediana ~1h45 (quartis 1h–2h40) | em 26% dos episódios | — | **candidato** (controles sem chuva no sul → 0% artificial) |
| Vento A603 Xerém, A610 Pico do Couto; vento 925/850 hPa da sondagem | — | sem diferença | ~0,5 | **fora** |

Leitura: "efeito dominó" em escalas — dia úmido/instável/pressão baixa (horas antes) → Baixada não seca à
tarde → vento do mar se intensifica no litoral → às vezes chuva no pé da serra → nuvem cresce e raios
(notebook 03) → chuva torrencial. Os sinais de grande escala indicam **o dia** perigoso, não a hora.
Ressalvas: pressão pode ter componente sazonal; 19 episódios noturnos (amostra pequena).
