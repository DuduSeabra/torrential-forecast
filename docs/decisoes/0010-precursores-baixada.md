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
