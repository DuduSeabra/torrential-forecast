# 011 — Resolução sub-horária (10–15 min)
Data: 2026-12-09 · Status: decidido (ADR 0014 — D1-A, D2-A, D3, D4, D5, D6-A)

## Pergunta
Vale a pena passar o nowcasting de Petrópolis da resolução horária para 15 min? E, se valer, como
fazer isso? A pergunta tem cinco partes:
- como definir o alvo;
- como medir a antecedência;
- como fazer o controle de qualidade;
- quais baselines usar;
- como avaliar, sabendo que o teste 2021–2026 já foi usado.

## Por que importa para Petrópolis
No teste final da Fase 3 (notebook 10; ADR 0011, seção "Teste final da Fase 3"), a logística de
referência, com orçamento de 2 avisos por semana, teve este desempenho:
- avisou antes do início em **55%** dos episódios ≥ 40 mm/h;
- garantiu **≥ 20 min** de antecedência em só **15%** deles.

Grande parte desse problema vem do relógio. Com tabela horária, o alvo é "a hora cheia que termina
às HH:00 tem ≥ 40 mm". Isso cria três limitações:
- o modelo só emite aviso de hora em hora;
- o "início" de um episódio só é conhecido com precisão de 1 h;
- a antecedência garantida é medida a partir de (início − 1 h), o que é conservador e grosseiro.

A chuva convectiva da serra cresce em dezenas de minutos. Uma resolução de 15 min dá ao modelo duas
coisas:
- **ver a rampa** da chuva (ex.: 5 → 12 → 20 mm em 15 min);
- **emitir avisos 4× por hora**.

Dados que já temos nessa resolução:
- **INEA:** 15 min regulares;
- **CEMADEN:** registros a cada 10 min quando chove e ~1 h quando não chove;
- **satélite já baixado:** ABI a cada 10–15 min e GLM contínuo, em data/interim/goes.

## Papers e documentos analisados
| Ref | Ano | Venue | Dados | Método | Resultado principal | Limitações | Relevância | Lido? |
|---|---|---|---|---|---|---|---|---|
| [Weiss](https://ascelibrary.com/doi/10.1061/JYCEAJ.0001008) | 1964 | J. Hydraulics Div. (ASCE) | teoria + registros | razão entre máximo "verdadeiro" (janela móvel) e máximo em intervalo fixo | Clássico: o máximo em 1 intervalo fixo subestima o máximo verdadeiro; o fator de correção ~1,13 vem desse trabalho | antigo; é para estatística de projeto, não para alerta | média (explica o efeito) | não (só resumo/citação) |
| [Dunkerley](https://doi.org/10.5194/esurf-7-345-2019) | 2019 | Earth Surface Dynamics | pluviógrafos de alta resolução, Austrália | análise de "bursts" de intensidade | Agregar para 1 h esconde rajadas curtas de alta intensidade; intensidades em 10–30 min têm mais poder explicativo para impactos (erosão) do que 1 h ou mais | erosão, não alerta; clima diferente | média | parcial |
| [Gariano et al.](https://link.springer.com/article/10.1007/s11069-019-03830-x) | 2019 | Natural Hazards | chuva × deslizamentos, Itália | limiares com resoluções de 1 h a 24 h | (só título/resumo) Resolução temporal mais grossa altera os limiares de disparo de deslizamentos | não li o texto (acesso bloqueado) | média | **não** |
| [NWS CRH TA 25-02](https://www.weather.gov/media/crh/publications/TA/TA_2502.pdf) (Lincoln) | 2025 | NWS Technical Attachment | casos de flash flood + MRMS 10 min | verificação de antecedência de avisos de enxurrada | **Dados horários foram considerados grossos demais para estatística de antecedência**; esses casos foram excluídos e só ficaram os com dados de 10 min. Eventos sem aviso entram com **0 min**. Antecedência média do método 4-Panel: 77 min (FFW base) e 32 min (FFW "considerable"); mediana neste último: 0 min | os horários dos relatos de impacto atrasam, o que infla a antecedência | **alta** (método de verificação) | sim (PDF) |
| [NOAA Tech. Memo NWS FCST 32](https://repository.library.noaa.gov/view/noaa/30543/noaa_30543_DS1.pdf) | 1987 | NOAA | — | definição operacional | Antecedência = tempo entre emissão do aviso e primeiro evento na área; evento já em curso no momento do aviso = 0 min | antigo | média | não (só citação via busca) |
| [Pontes, França & Carvalho](https://revistas.ufrj.br/index.php/aigeo/) | ≈2023 | Anuário do Inst. de Geociências (UFRJ) | Sistema de Alerta de Cheias do INEA, RH-III (Médio Paraíba) | retroanálise dos alertas | O estágio "Atenção" eleva muito a taxa de falso alarme. O **atraso entre a transmissão dos dados e sua disponibilidade no servidor do INEA** também gera falsos alarmes. 60% dos alertas vieram de frentes frias/ZCAS | rios, não chuva intensa; outra região | média (latência real dos dados do INEA) | sim (resumo + partes) |
| [Pirone, Del Giudice & Pianese](https://iris.unina.it/retrieve/0135dbab-4889-45ae-a27d-ac8dd60a19c5/EGU_2023_Pirone_Del%20Giudice_Pianese.pdf) | 2023 | EGU (resumo) | só pluviômetros, Ischia (Itália) | rede neural, previsão de curtíssimo prazo | (snippet) Supera a persistência em todos os horizontes; os autores notam que, em chuva convectiva, a antecedência possível é curta | resumo de congresso | média | **não** (HTTP 403) |
| [Villalobos-Herrera et al.](https://pmc.ncbi.nlm.nih.gov/articles/PMC9826504/) e [RainfallQC](https://pypi.org/project/rainfallqc/) | 2022 / 2026 | QJRMS / pacote | QC sub-horário | já analisados na [pesquisa 004](004-controle-de-qualidade-pluviometros.md) | Limiares de 15 min, teste de tombos rápidos, vizinhos | — | alta (QC) | ver 004 |

Fontes regionais sobre critérios de alerta:
- **Alerta Rio (CTNE, 2012):** acumulados de 1 h, 24 h e 96 h com três níveis. Vi só snippet; não
  consegui ler a tabela de limiares nem confirmar se a janela é móvel.
- **CEMADEN:** o painel de alertas usa acumulados recentes, mas não achei documento público que
  defina a janela.

Por isso, **não afirmo** que os órgãos usam janela móvel; isso continua sendo pergunta em aberto.

## O que os nossos dados já mostram (inspeção, não modelo)
Fiz um teste rápido em 11 postos do INEA a até 8 km do centro da área sul, com 15 min brutos e sem
QC. Comparei os episódios encontrados de dois jeitos:
- **janela móvel de 60 min**, avaliada a cada 15 min;
- **hora cheia fixa** (o que usamos hoje).

Episódios são separados por > 6 h, como no ADR 0011.

| Limiar | Episódios com janela móvel | Episódios com hora fixa | Só na janela móvel | Atraso da hora fixa em relação à móvel (mediana; distribuição) |
|---|---|---|---|---|
| ≥ 20 mm | 625 | 520 | 116 | 15 min; 0 / 15 / 30 / 45 min ≈ 140 / 149 / 114 / 98 casos |
| ≥ 40 mm | 193 | 151 | 47 | 15 min; 0 / 15 / 30 / 45 min = 63 / 32 / 29 / 22 casos |

Leitura (minha inferência):
1. A hora fixa **perde ~1 em cada 4 episódios** ≥ 40 mm (47 de 193). São chuvas de 40 mm em 60 min
   divididas entre duas horas cheias. Isso é o efeito de Weiss (1964) nos nossos dados.
2. Quando as duas definições detectam o episódio, a hora fixa o "vê" **0–45 min depois**
   (mediana 15 min). Esse ganho é **mecânico**: vem só da forma de medir, sem nenhum modelo melhor.
3. Atenção: mudar para janela móvel **muda o alvo**. Ele fica ~28% mais frequente, e os números da
   Fase 3 deixam de ser diretamente comparáveis. O baseline também precisa ser refeito na nova
   definição.

## O que a literatura converge / onde diverge
- **Converge:**
  - resolução horária esconde picos curtos (Weiss; Dunkerley; Gariano, só pelo resumo);
  - verificação de antecedência exige dados sub-horários (NWS TA 25-02);
  - evento não avisado ou avisado já em curso conta como **0 min** (NWS 1987 e 2025).
- **Diverge / não achei:**
  - não encontrei estudo que meça diretamente quanto de *antecedência preditiva* se ganha ao
    passar de 1 h para 15 min com pluviômetros;
  - os resumos que vi (Pirone 2023) dizem que, em convecção, a antecedência possível é curta;
  - também não achei literatura metodológica sobre **teste prospectivo ("shadow mode")** de
    sistemas de alerta de chuva. O que proponho abaixo é prática de ML (congelar modelo, avaliar
    em dados futuros), não um protocolo meteorológico publicado.
- **Eu infiro:**
  - a parte "mecânica" do ganho, ~15 min na mediana, é quase certa;
  - a parte "preditiva" (ver a rampa em 15–30 min) é incerta. O pluviômetro só mede quando já
    chove; por isso o satélite em 10–15 min, que na escala horária não ajudou (ADR 0013), merece
    um novo teste na escala fina.

## Opções para o projeto

### D1 — Definição do alvo
- **A — Janela móvel de 60 min ≥ 40 mm (e ≥ 20 mm), avaliada a cada 15 min.**
  - Prós: mantém o limiar do ADR 0004 (mm em 1 h, como os órgãos falam); captura os ~25% de
    episódios perdidos pela hora fixa; o início do evento fica definido com precisão de 15 min.
  - Contras: alvo novo, então é preciso refazer os baselines; amostras vizinhas ficam muito
    correlacionadas (a janela se sobrepõe 75%).
- **B — Intensidade em 15 min (ex.: ≥ 15 mm em 15 min).**
  - Prós: capta o pico mais curto.
  - Contras: não há limiar operacional de 15 min definido para Petrópolis; é muito ruidoso
    (QC mais difícil) e ainda mais raro.
- **C — Manter o alvo horário fixo e só atualizar as variáveis a cada 15 min.**
  - Prós: comparável com a Fase 3.
  - Contras: continua perdendo os ~25% de episódios e o início continua grosseiro.

### D2 — Grade temporal comum
- **A — Grade de 15 min.**
  - INEA: exato.
  - CEMADEN: o registro de 10 min que cruza a fronteira de 15 min é repartido pela fração do
    tempo. Por exemplo, o registro de :10–:20 vai ½ para o bloco que termina em :15 e ½ para o
    bloco seguinte.
  - Sem chuva, o CEMADEN registra de hora em hora; isso vale 0, exceto em lacuna, como já faz
    `agregar`.
- **B — Grade de 30 min.**
  - Prós: exata para as duas redes.
  - Contras: perde metade da resolução; ganho mecânico menor.
- **C — Grade de 10 min só com CEMADEN.**
  - Contras: perde o INEA, que é a rede com mais história (desde 2011) e cobre bem o 1º distrito.

### D3 — Controle de qualidade sub-horário
Uma só proposta, em duas camadas:
1. **Herdar as flags horárias do ADR 0006.** Hora suspeita numa estação → os 4 blocos de 15 min
   dela ficam inválidos.
2. **Checagens de 15 min novas** (pesquisa 004):
   - limite físico por bloco: Villalobos-Herrera usa 13–20 mm/15 min como *suspeito* no Reino
     Unido; para Petrópolis, calibrar pelo máximo dos casos confirmados, como 15/02/2022;
   - pico isolado, isto é, bloco alto com vizinhos a ≤ 5 km secos e sem chuva na própria estação
     nos blocos adjacentes;
   - rodar o RainfallQC sub-horário como auditoria, como no ADR 0006.

### D4 — Antecedência
- Início do episódio = **primeiro bloco de 15 min em que o acumulado móvel cruza o limiar**.
- **Antecedência** = início − primeiro aviso do grupo, em minutos (contínuo).
- Aviso emitido no mesmo bloco ou depois = **0 min**, como o NWS.
- Métricas a reportar:
  - % avisados antes;
  - % com ≥ 20 e ≥ 40 min;
  - mediana da antecedência entre todos os episódios, contando 0 para os não avisados.
- O orçamento continua em avisos por semana de Nov–Mar, com avisos fundidos em 3 h (ADR 0011).

### D5 — Baselines e frequência
- Os baselines são recalculados no novo alvo:
  - climatologia;
  - persistência do acumulado móvel ("se já está em X mm/60 min, avisa");
  - **taxa de aumento** (acumulado nos últimos 15/30 min);
  - a logística de referência refeita com variáveis de 15 min;
  - LightGBM só depois.
- O modelo roda a cada 15 min.

### D6 — Protocolo de avaliação (o teste 2021–2026 já foi usado)
- **A — Congelar e esperar (teste pseudo-prospectivo no verão 2026/27).**
  1. Desenvolver com todos os dados até 2026-11-21 (último dado já baixado), com validação
     cruzada por temporada.
  2. **Antes de baixar** qualquer dado posterior, congelar código, modelo e limiares num commit
     com tag.
  3. Em abril/2027, baixar de 2026-11-22 a 2027-03-31 (~18 semanas de verão) e avaliar uma única
     vez.
  - Prós: teste honesto sem precisar de pipeline em tempo real.
  - Contras: só ~1 temporada, ou seja, poucos episódios ≥ 40 mm (a variação entre temporadas foi
    grande: PR-AUC h=2 de 0,002 a 0,087); resultado só em abril.
  - Observação: o notebook 10 não tinha data final de teste, então 1–21/11/2026 já foi visto
    (incluído no teste 2021–2026). Por isso o teste prospectivo começa em 2026-11-22.
- **B — "Shadow mode" de verdade (tempo real).**
  - Rodar a cada 15 min durante o verão, com dados baixados ao vivo, e registrar os avisos.
  - Prós: mede também a latência real dos dados; Pontes et al. mostram que o atraso de
    transmissão do INEA gera falsos alarmes.
  - Contras: exige pipeline ao vivo (API/PED do CEMADEN, INEA) e computador ligado; muito mais
    trabalho agora.
- **C — Só validação cruzada retrospectiva (2008–2026), sem teste intocado.**
  - Prós: resultado imediato.
  - Contras: sem garantia contra superajuste das escolhas; não recomendado depois de já termos
    usado o teste.

## Recomendação (e por quê)
- **D1-A, D2-A, D3 (as duas camadas), D4, D5 e D6-A.**
  - O ganho mecânico (~25% mais episódios detectados e ~15 min de antecedência na mediana) é real
    e barato.
  - A janela móvel preserva o limiar que os órgãos usam em mm/h.
  - A grade de 15 min aproveita o INEA inteiro.
- **D6-A** dá um teste honesto sem obrigar a construir um sistema em tempo real agora.
  - Se o modelo de 15 min ficar bom, **D6-B** vira o passo seguinte.
- **Ordem sugerida:**
  1. Notebook 11: construir a tabela de 15 min com QC e o catálogo de episódios na janela móvel,
     e comparar com o catálogo horário.
  2. Notebook 12: baselines na nova escala.
  3. Só então reavaliar o satélite em 15 min (ADR 0013, D3, segunda etapa).
- **Custo:** a tabela de 15 min tem ~4× mais linhas que a horária (~660 mil × ~45 estações). Ainda
  cabe em CPU local; não precisa de GPU.

## Perguntas em aberto
1. Alerta Rio, CEMADEN e Defesa Civil de Petrópolis usam acumulado **móvel** de 1 h? Não consegui
   confirmar na documentação pública.
2. Qual é a latência real dos dados do CEMADEN e do INEA em operação? Ela limita a antecedência
   útil (Pontes et al.) e só o D6-B mede isso.
3. Uma temporada de teste prospectivo é suficiente? Provavelmente vai ser preciso acumular 2–3
   verões para ter intervalos de confiança úteis.
4. O registro horário do CEMADEN em dias secos: a primeira gota de um evento cai num registro de
   10 min ou chega atrasada? Verificar no notebook 11.

## Referências (links)
- Weiss (1964): https://ascelibrary.com/doi/10.1061/JYCEAJ.0001008
- Dunkerley (2019): https://doi.org/10.5194/esurf-7-345-2019
- Gariano et al. (2019): https://link.springer.com/article/10.1007/s11069-019-03830-x
- NWS CRH TA 25-02 (2025): https://www.weather.gov/media/crh/publications/TA/TA_2502.pdf
- NOAA Tech. Memo NWS FCST 32 (1987): https://repository.library.noaa.gov/view/noaa/30543/noaa_30543_DS1.pdf
- Pontes, França & Carvalho, Anuário do IGEO/UFRJ: https://revistas.ufrj.br/index.php/aigeo/
- Pirone et al. (EGU 2023): https://iris.unina.it/retrieve/0135dbab-4889-45ae-a27d-ac8dd60a19c5/EGU_2023_Pirone_Del%20Giudice_Pianese.pdf
- Pesquisa 004 (QC sub-horário): [004-controle-de-qualidade-pluviometros.md](004-controle-de-qualidade-pluviometros.md)
