# 0013 — Satélite (ABI banda 13 + GLM) como variáveis: subestudo na era do satélite, resolução horária

Data: 2026-12-07 · Status: aceita · Pesquisa: [010](../research/010-variaveis-de-satelite.md) (D1-A, D2-A, D3-A)

## Contexto
A logística (degrau 4) é o modelo de referência (ADR 0012). Ela melhora pouco nos temporais de tarde, que nascem sobre a cidade sem sinal prévio nas estações.

O satélite vê a nuvem crescendo e os raios aumentando. Em 2022 isso apareceu 7–45 min antes da chuva forte (ADR 0009). O problema é que só há satélite moderno desde dez/2017, e GLM desde fev/2018.

## Decisão
1. **Variáveis (D1-A, mínimo).**
   - **Áreas:**
     - disco local de ~25 km em torno do 1º distrito, deslocado pela paralaxe de uma nuvem de 9 km (como no ProbSevere);
     - setor a montante, ao sul e sudoeste (Baixada e baía).
   - **ABI banda 13** (10,3 µm), em cada área:
     - temperatura do topo: mínimo e p10;
     - fração da área abaixo de 235 K;
     - maior resfriamento em 15 e 30 min dentro da última hora.
   - **GLM:** flashes nos últimos 15 min e nos 15–60 min antes, a tendência (diferença entre as duas taxas) e a área média dos flashes. Raios do GLM já vêm corrigidos de paralaxe.
   - **Sem bandeira binária de "lightning jump":** com o GLM ela tem FAR de 75–82%.
   - **Atraso:** a linha da hora t só usa imagens cuja varredura começou até t − 15 min. Os raios valem até t.
   - **Sem a hora do dia (ADR 0009).** O teste do relógio é repetido e reportado.
2. **Avaliação (D2-A).**
   - **Período:** subestudo só na era do satélite, dez/2017–jun/2021, e só nov–mar. A validação é um ano hidrológico por vez.
   - **O teste a partir de 2021-07-01 continua intocado.**
   - **Comparação:** em pares, nas mesmas horas: logística de referência × logística + satélite.
   - **Satélite como ajuste:** o logit da logística de referência entra como offset, e só os pesos do satélite são aprendidos no período curto.
   - **Escolha das variáveis** (raio, altura da paralaxe, quais entram) com o alvo **≥ 20 mm**; **confirmação** com ≥ 40 mm.
   - **Incerteza:** bootstrap pareado por dia com chuva (Gilleland 2020).
3. **Resolução horária por enquanto (D3-A).**
   - Reportar à parte "avisados antes" e "≥ 20 min garantidos". A medida horária subestima ganhos de 20–40 min.
   - Se o satélite mostrar ganho, a passagem para 15 min vira o passo seguinte.
4. **Pipeline (D4).**
   - Guardar por dia o **recorte de ~200 × 200 km da banda 13** e a **lista de raios do GLM** no recorte, em `data/interim/goes/`, num processo que retoma de onde parou.
   - As variáveis são calculadas depois, a partir dos recortes. Os mesmos recortes servirão para deep learning.

## Ajuste já feito (2026-12-07): temporada 2019/20
2019/20 não teve episódio ≥ 40 mm por **falha de dados**, não por seca:
- mediana de **4** estações do sul com dado no verão, abaixo do mínimo de 5 (ADR 0011);
- só **40%** das horas com alvo válido.

O desenvolvimento real fica com **3 temporadas com eventos** (2017/18, 2018/19, 2020/21):
- ≥ 40 mm: **30 episódios em nov–mar** (35 no ano todo);
- ≥ 20 mm: **92 episódios em nov–mar**.

O fold 2019/20 é mantido só onde o alvo é válido.

## Consequências
- Com ~30 episódios, só ganhos grandes serão distinguíveis do acaso. O resultado vem com intervalo de confiança.
- **Download estimado:**
  - banda 13: ~10 h por temporada nov–mar;
  - GLM: ~6 h por temporada nov–mar;
  - < 1 GB em disco por temporada.
  - Roda em segundo plano no computador local.
- As bandas de vapor d'água e de glaciação (D1-B) ficam para depois, se a banda 13 + GLM mostrarem ganho.
