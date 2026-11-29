# 007 — Precursores na Baixada Fluminense / Raiz da Serra / Rio para a chuva torrencial no sul de Petrópolis
Data: 2026-11-29 · Status: decidido (ADR 0010 — Opção B)

## Pergunta
Condições observáveis **abaixo da serra** (Baixada Fluminense, Raiz da Serra, região metropolitana do Rio) —
vento, umidade, chuva, raios, instabilidade — antecedem os episódios torrenciais do sul de Petrópolis
com frequência e antecedência suficientes para entrar no modelo? (Regra do usuário: só entra se tiver relação.)

## Por que importa para Petrópolis
- O 1º distrito fica no alto da escarpa voltada para a Baía de Guanabara; o ar que alimenta as tempestades
  passa pela Baixada antes de subir a serra.
- Em 15/02/2022: vento **sul, perpendicular à serra** (Alcântara et al. 2023, pesq. 002) e núcleos de chuva
  "entre a Baixada e Petrópolis" às 13h30, ~2 h antes da chuva forte (relatório da Defesa Civil, pesq. 005).
- O teste de satélite (notebook 03) mostrou que, quando a célula nasce sobre a cidade, os sinais locais
  fortes vêm só 10–25 min antes. Precursores **a montante** podem ser o que falta para chegar a 20–30 min
  (ADR 0009) — inclusive nos ~1 em 5 episódios noturnos, em que o satélite visível não funciona.

### Conceitos rápidos
- **Barlavento / sotavento:** a encosta que "recebe" o vento (barlavento) força o ar a subir e chove mais;
  a do lado oposto (sotavento) recebe ar que desce e seca. Para Petrópolis, com vento do sul/do mar, o
  1º distrito e a escarpa ficam a barlavento; com vento de noroeste (do interior), invertem.
- **Brisa marítima:** de dia a terra esquenta mais que o mar; forma-se um vento do mar para a terra que
  carrega umidade e, ao encontrar a serra, ajuda a levantar o ar (mais nuvens à tarde).
- **Sondagem (radiossonda):** balão lançado 2×/dia (00 e 12 UTC) que mede temperatura, umidade e vento em
  altura — dá a instabilidade do dia (CAPE, índices K e TT, usados pela Defesa Civil em 2022).

## Fontes analisadas
| Ref | Ano | Venue | Dados | Método | Resultado principal | Limitações | Relevância | Lido? |
|---|---|---|---|---|---|---|---|---|
| [Tavares & Ferreira](https://revistas.ufpr.br/revistaabclima/article/view/71123) | 2020 | Rev. Bras. Climatologia | Chuva diária 1980–2017, 5 estações principais (ANA) em Petrópolis + 7 complementares | Eventos ≥P95 (e P99 do P95), mapas × hipsometria, correlação chuva × altitude | Todos os eventos mais extremos em dez/jan. **Frentes frias e massa polar (ar vindo do sul/do mar) → maiores volumes a barlavento da Serra do Mar; umidade vinda do interior do continente → maiores volumes a sotavento.** Orografia explica a distribuição (R² > 0,5 em 80% dos eventos) | Dados diários; 5 eventos; sem análise horária nem de precursores | **alta** | sim (PDF) |
| Alcântara et al. 2023 ([NHESS](https://nhess.copernicus.org/articles/23/1157/2023/)) | 2023 | NHESS | Caso 15/02/2022 | Sinótico + radar + pluviômetros | Vento sul perpendicular à serra transformou a nuvem orográfica em célula convectiva; frente fria + ZCAS + cavado | Um evento | alta | parcial (pesq. 002/006) |
| [Luiz-Silva & Oscar-Júnior](https://pmc.ncbi.nlm.nih.gov/articles/PMC9169958/) | 2022 | Natural Hazards | 56 postos ANA/INMET, 1940–2014 | Índices de extremos (RClimDex) | Extremos do estado modulados por **frentes frias** e **ZCAS**; Serra do Mar estimula chuva orográfica; **brisa marítima** concentra umidade entre a serra e o mar (R95p > 500 mm) | Escala estadual e diária; não trata de precursores nem de Petrópolis | média | parcial (~40% verbatim) |
| [Analysis of Extreme Precipitation Events in the Mountainous Region of RJ](https://doi.org/10.3390/cli11030073) | 2023 | Climate (MDPI) | — | — | Segundo o resumo: circulação orográfica + brisa marítima + ZCAS + frentes causaram os eventos estudados | — | média | **não lido** (403) |
| Estudos sobre brisa e topografia na RMRJ ([UFRJ](https://revistas.ufrj.br/index.php/aigeo/article/download/6971/5538/13730)); frentes frias na Região Serrana (Seluchi, 1998–2010) | — | — | — | — | Brisa marítima + topografia + ilha de calor geram convecção local na RMRJ; frentes frias com potencial para chuva intensa na Serrana | — | baixa–média | só snippet |

**Não foi encontrado** nenhum estudo que quantifique, hora a hora, sinais na Baixada/Rio que antecedam a
chuva torrencial em Petrópolis. **É uma lacuna — o nosso teste seria uma contribuição original.**

## Dados disponíveis (acesso verificado em 2026-11-29 quando indicado)
| Precursor | Fonte | Resolução / histórico | Acesso |
|---|---|---|---|
| Instabilidade, umidade e **vento em altura** (perfil) | Sondagem do Galeão (IGRA2/NOAA, estação `BRM00083746`) | 00 e 12 UTC; **1961–2026** | ✅ verificado: download público (25 MB). O arquivo de Wyoming não respondeu para 2022 |
| **Vento e umidade à superfície** na Baixada/Rio | INMET estações automáticas (ex.: Xerém/Duque de Caxias, Vila Militar, Pico do Couto — códigos a confirmar no catálogo) | horária; desde ~2000–2010 | ⚠️ portal público, mas o download automatizado daqui falhou → baixar pelo navegador |
| **Chuva na Raiz da Serra e na Baixada** | INEA (mesma pasta pública do Drive; Raiz da Serra já baixada, coordenada da ficha errada) | 15 min; 2008– | ✅ já usamos o Drive |
| Chuva na Baixada | CEMADEN PED (Magé, Duque de Caxias, Guapimirim…) | 10 min; 2013– | ✅ mesmo processo já usado (pedido no PED) |
| Chuva no Rio | Alerta Rio (~26 pluviômetros) | 15 min; 1997– | ⚠️ página de download bloqueia acesso automático (403) → navegador ou e-mail |
| **Raios e topos de nuvem na Baixada** | GOES GLM + ABI (já implementado, notebook 03) | 20 s / 10 min; GLM 2018– | ✅ só ampliar o recorte |
| Situação sinótica (frentes, ZCAS, vento em 850 hPa) | ERA5 | horária, 0,25°; 1940– | ⚠️ conta no CDS; só para treino (atraso de dias) |

## O que a literatura converge / onde diverge
- **Converge:** os extremos da Região Serrana vêm de **frentes frias, ZCAS e convecção reforçada pela serra**;
  a **direção do fluxo** decide onde chove mais — ar do sul/do mar favorece a escarpa e o 1º distrito
  (barlavento); ar do interior favorece o lado norte (sotavento). A brisa marítima concentra umidade
  entre o mar e a serra.
- **Lacuna:** ninguém mediu, hora a hora, **quanto tempo antes** esses sinais aparecem abaixo da serra.
- *Eu infiro* três precursores testáveis:
  1. **Vento virando para sul/sudeste e umidade subindo** na Baixada (INMET) e vento sul em baixos
     níveis na sondagem das 12 UTC (Galeão);
  2. **Chuva/raios/topos frios na Baixada e na Raiz da Serra** antes de chegarem ao 1º distrito (INEA, CEMADEN, GLM/ABI);
  3. **Ambiente instável e úmido** na sondagem da manhã (CAPE, água precipitável, índice K).

## Opções para o projeto
Teste comum: catálogo dos **95 episódios** torrenciais do sul (notebook 02/ADR 0009) × **dias de controle**
(nov–mar, úmidos, sem chuva forte no sul). Para cada precursor: com que frequência aparece antes dos
episódios vs nos controles, e com quanta antecedência.

### Opção A — Só dados já acessíveis por script
Sondagens do Galeão (IGRA2) + chuva INEA da Raiz da Serra/Baixada + GLM/ABI num recorte maior (episódios 2018+).
- **Prós:** sem depender de downloads manuais; cobre os 3 precursores (vento em altura, chuva/raios abaixo da serra, instabilidade).
- **Contras:** vento só 2×/dia (sondagem) — não vê a virada do vento hora a hora.

### Opção B — A + estações automáticas do INMET (vento/umidade horários)
- **Prós:** mede diretamente a hipótese principal (vento sul/brisa chegando, umidade subindo) hora a hora,
  inclusive à noite. **Contras:** você baixa os CSVs pelo navegador (portal do INMET), uma vez.

### Opção C — B + Alerta Rio + ERA5
- **Prós:** quadro completo. **Contras:** mais downloads manuais e conta no CDS; o ganho sobre B é incerto.

## Recomendação (e por quê)
**Opção B.** É a que testa de verdade a sua hipótese — "o que acontece na Baixada antes" — com vento e
umidade hora a hora, e cobre os episódios noturnos. O resto (sondagem, INEA, satélite) já está ao alcance
do código. Alerta Rio e ERA5 ficam para depois, se B mostrar relação.

## Perguntas em aberto
1. Quais estações do INMET na Baixada/Rio têm série longa e boa (Xerém? Vila Militar? Pico do Couto, no alto da serra)?
2. Qual a coordenada correta da estação INEA Raiz da Serra (inventário do Drive)?
3. Os episódios noturnos são mais ligados a frentes frias (vento sul) do que os da tarde?
4. A antecedência dos precursores abaixo da serra chega a 20–30 min (ADR 0009)?

## Referências (links)
Ver tabela acima e [referencias.bib](referencias.bib).
