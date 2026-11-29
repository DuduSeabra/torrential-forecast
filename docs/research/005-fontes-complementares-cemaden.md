# 005 — Fontes complementares ao CEMADEN (validação e preenchimento de falhas)
Data: 2026-11-24 · Status: decidido (ADR 0007 — Opções A + B)

## Pergunta
Que outras fontes de chuva em Petrópolis permitem **confirmar, corrigir ou completar** os
pluviômetros CEMADEN nos momentos em que eles falham (lacunas, zeros falsos, picos espúrios),
sobretudo nos eventos de 2022, e ajudam a explicar a queda no nº de eventos após 2019?

## Por que importa para Petrópolis
A EDA (notebook 01) mostrou, nos 21 arquivos do PED:
- **Alto da Serra (CEMADEN) sem nenhum registro** durante o evento de 15/02/2022;
- **Morin com zero** enquanto estações a 1–6 km registraram >100 mm (possível zero falso);
- picos de um único registro de 140–228 mm (Itaipava, Vale do Cuiabá, Rua Amazonas) — fisicamente implausíveis;
- cobertura de 72–94% por estação e queda forte de eventos ≥40 mm/h a partir de 2019.

Se o alvo do modelo está errado justamente nos extremos, o modelo aprende errado. Uma segunda rede
independente é a forma mais robusta de checar isso (pesquisa [004](004-controle-de-qualidade-pluviometros.md):
"extremos devem ser validados por coerência com vizinhos").

## Fontes analisadas
| Ref | Ano | Tipo | O que traz | Relevância | Lido? |
|---|---|---|---|---|---|
| [Defesa Civil de Petrópolis — Relatório do evento de 15/02/2022](https://www.petropolis.rj.gov.br/pmp/phocadownload/defesa-civil/relatorios/2025/Relatrio%20-%20%20Eventos%20chuvosos%20de%2015%20de%20fevereiro%20de%202022.pdf) | 2025 | Relatório oficial | Lista **três redes** em operação no evento: INEA (Alerta de Cheias), CEMADEN RJ (estadual) e CEMADEN BR (nacional). Máximos horários: **Alto da Serra (INEA) 125,8 mm/h às 17h15**, Cel. Veiga (INEA) 111,4 mm/h às 18h15, Dr. Thouzet (CEMADEN RJ) 100,2 mm/h às 18h06. Maior total: **São Sebastião GEO (CEMADEN BR) 260 mm entre 15h30 e 18h50**. Totais que batem com nossos dados: Independência2 151,58 (nós: 148,0), Rua Araruama 133,1 (nós: 134,1), Rua Amazonas 111 (nós: 111,0). Evento entre ~15h15 e 19h30 (local). Defesa Civil usou o radar do Alerta Rio e o GOES-16 | **alta** | sim (texto completo) |
| [INEA — Orientações para uso dos dados](https://www.inea.rj.gov.br/wp-content/uploads/2025/07/Orienta%C3%A7%C3%B5es_Drive.pdf) + [pasta pública no Google Drive](https://drive.google.com/drive/folders/1jOfCAhb8llozzsAOE-KW9NJYC_ivcgNx?usp=share_link) | 2023 | Doc. de acesso | **Estações telemétricas com leitura a cada 15 min desde 2008**, chuva e nível de rio, por estação; pastas "dados verificados" (corrigidos pelo INEA) e "dados em verificação" (brutos). Horário **local até 2014 e UTC a partir de 2015**. Também: dados diários convencionais (décadas anteriores, Access97/Hidro), inventário de estações, e uma pasta "Descargas Atmosféricas" (raios). Acesso livre, sem cadastro | **alta** | sim (guia); pasta: só nível superior |
| [Comitê Piabanha — Monitoramento hidrometeorológico (dez/2022)](https://www.comitepiabanha.org.br/piabanha/monitoramento/monitoramento-hidrometeorologico-rb-2022.pdf) | 2022 | Inventário | Tabela de estações da bacia (fonte INEA + HidroWEB/ANA). Em Petrópolis: pluviômetros do **INEA** (Bomfim, Coronel Veiga, Corrêas, Cuiabá, Independência, LNCC, Pedro do Rio, Petrópolis, Sítio das Nascentes), da **ANA** (Itamarati-SE, Rio da Cidade, Pedro do Rio, Bingen), da **COPPE/UFRJ** (Parque Petrópolis, Esperança, Morin, Liceu Carlos Chagas, Poço Tarzan, Rocio 2), INMET (Granja Jurity) e outros. Também lista estações CEMADEN que **não vieram no nosso download**: Alto da Serra1 e Alto da Serra2 (duas!), Rua Paraná/Quitandinha, Corrêas, Araras 2 | **alta** | sim (tabela) |
| [Meira, dissertação UFPB](https://repositorio.ufpb.br/jspui/handle/123456789/23143) (publicada como artigo no [J. Hydrology 2022](https://www.sciencedirect.com/science/article/abs/pii/S0022169422009301)) | 2021 | Dissertação | **QC específico da rede CEMADEN** (10 min, 2014–2020, ~1.900–3.800 pluviômetros/ano). Filtros: ≥60 dias sem dados/ano; >35 dias com valor constante (entupimento); **pico >40 mm em 10 min**; >200 dias seguidos sem chuva; depois outliers espaciais com Índice Local de Moran (PySAL). Só **35% (2014) a 53% (2020)** dos pluviômetros passaram como alta qualidade. Acerto: 94,2% (alta qualidade) e 78,4% (defeituosos) | **alta** (método e limiares calibrados no Brasil) | dissertação: parcial (métodos e tabela 3); artigo: não (403) |
| [Estudo de vulnerabilidades da rede CEMADEN](https://www.researchgate.net/publication/344702224_CEMADEN_A_Study_of_Technological_Vulnerabilities_in_a_Natural_Disaster_Monitoring_Network) | 2020 | Artigo | Entupimento do pluviômetro é a ocorrência mais frequente; problemas de transmissão na rede de >5.000 equipamentos | média | só snippet |
| Alcântara et al. 2023 ([NHESS](https://nhess.copernicus.org/articles/23/1157/2023/), pesquisa 002) | 2023 | Artigo | Usou dados horários de INEA + CEMADEN; satélites (CHIRPS/MERGE/IMERG) subestimaram o evento de 2022 em 90% | alta | parcial |
| [MERGE/INPE](https://ftp.cptec.inpe.br/modelos/tempo/MERGE/GPM/MERGE_READ-ME.pdf) | 2025 | Produto | Satélite + pluviômetros, ~10 km; versão horária ainda "em atualização" (mai/2025) | baixa para extremos locais | só snippet |

## O que as fontes convergem / onde diverge
- **Nossos dados CEMADEN estão corretos onde existem**: os totais de 15/02/2022 batem com o relatório
  oficial com diferença ≤3 mm, e a hora do pico confirma que o PED entrega em **UTC**.
- **O problema é cobertura, não só qualidade**: em 15/02/2022 o maior total (260 mm, São Sebastião GEO)
  e o maior pico horário (125,8 mm/h, Alto da Serra do INEA) vieram de estações **que não temos**.
  Petrópolis tem pelo menos **cinco redes** (CEMADEN BR, CEMADEN RJ, INEA, ANA, COPPE/UFRJ).
- **O download do PED está incompleto**: os códigos vão de 330390602A a 330390628A, mas faltam
  601, 603, 604, 610, 616, 621 e 625. O inventário do Piabanha cita estações CEMADEN que não vieram
  (Alto da Serra1, Rua Paraná/Quitandinha, Corrêas, Araras 2) e o relatório cita estações "GEO"
  (São Sebastião GEO, Dr. Thouzet GEO, Quitandinha GEO). *Eu infiro* que as GEO são estações
  geotécnicas do CEMADEN (pluviômetro + umidade do solo) e podem estar em outra categoria no PED.
- **Falhas de pluviômetro são a regra, não a exceção** na rede CEMADEN: só ~metade passa num QC
  simples (Meira). O entupimento é a falha mais comum — exatamente o que produz zeros falsos.
- **Satélite não serve para preencher extremos**: subestima eventos convectivos curtos e localizados
  (90% em 2022). Continua útil como *contexto* (pesquisa 001/003), não como substituto do alvo.

### Sobre a queda de eventos depois de 2019 (hipóteses, ainda não testadas)
1. **Degradação da rede** — na tabela de Meira, o nº de pluviômetros com >200 dias seguidos sem
   chuva (sinal de entupimento) sobe de 1–36/ano (2014–2018) para 85 e 80 (2019 e 2020), no Brasil todo.
   *Eu infiro* que o mesmo pode ocorrer em Petrópolis.
2. **Menos estações ativas** — 6 das 21 foram desativadas (2017–2026).
3. **Variabilidade real do clima** — anos mais secos (ex.: La Niña/El Niño) também mudam a contagem.

Teste possível: comparar, ano a ano, o nº de eventos nas estações INEA (rede independente) com o
das estações CEMADEN vizinhas. Se só o CEMADEN cair, a causa é o equipamento.

## Opções para o projeto
### Opção A — Completar o próprio CEMADEN (novo pedido no PED)
Pedir as estações que faltam (códigos 601, 603, 604, 610, 616, 621, 625) e as estações GEO.
- **Prós:** mesmo formato, já sabemos ler; custo quase zero. **Contras:** não resolve falhas
  simultâneas da própria rede; depende do que o PED oferece.

### Opção B — Adicionar a rede telemétrica do INEA (15 min, 2008–)
Baixar da pasta pública as estações de Petrópolis e usá-las: (1) no QC, como vizinhos independentes;
(2) como estações adicionais de alvo/entrada, após harmonizar a resolução (15 → 30 ou 60 min) e o fuso.
- **Prós:** acesso livre; histórico desde 2008, ou seja, **cobre o evento de 2011**; rede independente
  (equipamento e manutenção diferentes); tem pasta de dados já verificados; mediu o Alto da Serra
  quando o CEMADEN falhou. **Contras:** resolução diferente (15 × 10 min); fuso muda em 2015;
  dados brutos precisam do mesmo QC; mais um formato para ler. Custo computacional desprezível (CPU local).

### Opção C — Pedir dados às outras redes (CEMADEN RJ, COPPE/UFRJ, Defesa Civil)
E-mail/LAI pedindo séries do CEMADEN RJ (Dr. Thouzet, Vila Felipe, João Xavier…) e da COPPE.
- **Prós:** estações justamente nas áreas de risco do 1º distrito. **Contras:** lento e incerto;
  não deve bloquear o projeto.

### Opção D — Preencher lacunas com satélite (MERGE/IMERG/GOES)
- **Prós:** cobertura total. **Contras:** subestima extremos em ~90% (2022); resolução de ~10 km
  maior que a escala das células de chuva. **Não recomendado para o alvo.**

## Recomendação (e por quê)
**A + B agora; C em paralelo, sem bloquear; D não.**
A é quase grátis e pode dobrar a densidade de estações no sul (foco do projeto). B traz uma rede
independente — a melhor ferramenta para separar "zero falso" de "chuva localizada" e "pico espúrio"
de "pico real" — e estende o histórico até 2008, incluindo 2011. Ordem sugerida: novo pedido no PED
(assíncrono) → baixar INEA → refazer a EDA com as duas redes antes de escrever o QC.

## Perguntas em aberto
1. As estações GEO e os códigos que faltam estão disponíveis no PED? Em qual categoria?
2. Quais estações INEA de Petrópolis estão na pasta "dados verificados" e qual o período de cada uma?
3. O INEA tem uma estação "Alto da Serra" (o relatório cita; o Embrapa cita o código 2243315) — confirmar no inventário.
4. CEMADEN RJ (estadual) disponibiliza séries históricas? Por qual canal?
5. A pasta "Descargas Atmosféricas" do INEA tem dados de raios úteis como feature (alternativa/complemento ao GLM)?
6. **Radar banda X do Morin** (atualização 2026-11-28): comprado pelo Bradesco (~R$ 7,56 mi) por um
   acordo de não persecução cível com o MPRJ (jun/2024), chegou em 24/09/2025, opera de forma contínua
   na Defesa Civil municipal; em set/2026 a prefeitura assinou cooperação para compartilhar os dados com
   o Estado (Defesa Civil/CEMADEN-RJ). **Não há acesso público conhecido** aos dados; histórico ≈ 1 estação
   chuvosa. O acordo de set/2026 é com a **Secretaria de Estado de Defesa Civil (Sedec-RJ)** e envia os
   dados a uma "base de dados estadual" (não nomeada); nenhuma das notícias cita site, formato,
   arquivamento ou acesso para pesquisa ([Prefeitura, 10/09/2026](https://www.petropolis.rj.gov.br/index.php/noticias-mobile/23589-petropolis-firma-parceria-com-o-estado-para-compartilhamento-de-dados-do-radar-meteorologico-e-fortalecimento-da-prevencao-na-regiao-serrana)).
   Pedir via Opção C (Defesa Civil municipal e Sedec-RJ/LAI). Fontes: [MPRJ](https://www.mprj.mp.br/web/guest/visualizar?noticiaId=200402),
   [Tribuna de Petrópolis](https://tribunadepetropolis.com.br/noticias/radar-meteorologico-ja-esta-em-funcionamento-e-subsidia-alertas-da-defesa-civil-em-petropolis/),
   [Acontece em Petrópolis](https://aconteceempetropolis.com.br/2026/09/10/petropolis-firma-parceria-com-o-estado-para-compartilhamento-de-dados-do-radar-meteorologico/).

## Referências (links)
Ver tabela acima e [referencias.bib](referencias.bib).
