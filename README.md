# Quanto custa dever no cartão e no cheque especial

[English version](README.en.md)

**Pergunta:** quanto custa, em juros, ficar devendo no cartão de crédito e no cheque especial, comparado com as outras formas de crédito para pessoa física?

**Resultado em 30 segundos**

- Em out/2026 o rotativo do cartão cobrou em média **446,0% ao ano**, 19,1 vezes a taxa do consignado do INSS.
- R$ 1.000 parados 12 meses nessa taxa virariam R$ 5.457 (ilustração); o teto da Lei 14.690/2023 limita essa dívida a R$ 2.000.
- A taxa do rotativo não caiu depois do teto: 15,05% ao mês em 2023 e 15,10% de jan/2024 a out/2026, diferença que um teste estatístico não distingue do acaso. No cheque especial, a média caiu 52,5% de 2019 para 2021, queda que coincide com o teto na taxa e com a Selic mais baixa.

**[Ver o painel](https://carvalhoo3.github.io/juros-cartao-cheque-especial/painel.html)**

![Taxa média de juros por modalidade](graficos/ranking_taxas.png)

Análise de dados históricos do Banco Central. Não é recomendação de investimento nem conselho financeiro para um caso específico.

## O que dá para fazer com isso

Para quem organiza o orçamento da casa ou atende clientes com dívida (RH, educação financeira, cooperativa, ONG):

1. **Tratar rotativo e cheque especial como emergência de poucos dias.** Na taxa média, cada mês no rotativo custa 15,19% e no cheque especial 7,42% do valor devido.
2. **Comparar a taxa antes de aceitar uma troca de dívida.** Na ilustração de R$ 1.000 por 12 meses, sair do cheque especial para o crédito pessoal não consignado na taxa média reduz os juros em R$ 222; para o consignado do INSS, em R$ 1.128. Vale olhar o custo efetivo total do contrato, que inclui tarifas e IOF.
3. **Pesquisar mais de uma instituição.** Na mesma modalidade a taxa muda muito: no rotativo, as 10% mais baratas cobravam até 125,0% ao ano e as 10% mais caras 885,1% ou mais.

## Perguntas

1. Qual modalidade cobra mais juros ao ano?
2. Quanto vira uma dívida de R$ 1.000 em 12 meses em cada modalidade (ilustração)?
3. O que aconteceu com a taxa do rotativo depois do teto de juros de janeiro de 2024?
4. Na mesma modalidade, quanto a taxa muda de uma instituição para outra?

## Conclusões

Números gerados pelo `analise.py` (também em `resultados/conclusoes.md` e `resultados/numeros.json`):

<!-- CONCLUSOES:INICIO -->
1. Ranking: em out/2026, a modalidade mais cara para pessoa física foi o cartão de crédito rotativo, com taxa média de 446,0% ao ano (15,19% ao mês), 19,1 vezes a taxa do consignado para aposentado e pensionista do INSS (23,3% ao ano), a mais barata da lista. Depois vêm o cartão de crédito parcelado (194,7%), o cheque especial (136,1%) e o crédito pessoal não consignado (113,8%).
2. R$ 1.000 em 12 meses (ilustração, juros compostos, sem pagamento): viram R$ 5.457 pela taxa do rotativo, R$ 2.946 no parcelado, R$ 2.361 no cheque especial, R$ 2.139 no crédito pessoal não consignado, R$ 1.264 no financiamento de veículos e R$ 1.233 no consignado do INSS. No cartão, o teto da Lei 14.690/2023 limita juros e encargos a 100% do valor original, então a dívida do rotativo fica em até R$ 2.000; a conta sem teto serve só para mostrar o tamanho da taxa.
3. Teto do rotativo: a taxa média quase não mudou. Foi 438,0% ao ano em 2023, 430,1% em 2024 (-1,8%) e 441,2% nos últimos 12 meses (+0,7% contra 2023). A lei limita o total de juros e encargos a 100% da dívida, não a taxa. No cheque especial, onde o teto é na própria taxa (8% ao mês desde 2020), a média caiu de 264,0% ao ano em 2019 para 125,5% em 2021 (-52,5%), e a taxa média mensal não passou de 7,80% desde jun/2020. Comparação antes e depois: mostra o que mudou, não prova a causa.
4. Diferença entre instituições: na janela de 16/11/2026 a 23/11/2026, entre as 62 instituições que informaram taxa de rotativo, as 10% mais baratas cobravam até 125,0% ao ano e as 10% mais caras 885,1% ou mais (mediana 442,8%). No cheque especial a faixa foi de 40,3% a 159,9%, e no crédito pessoal não consignado de 23,8% a 358,0%. No consignado do INSS ela é estreita: 20,6% a 25,1%.
5. Trocar dívida cara por mais barata reduz o custo: na mesma ilustração de R$ 1.000 por 12 meses, sair do cheque especial para o crédito pessoal não consignado na taxa média deixaria R$ 222 a menos de juros, e para o consignado do INSS, R$ 1.128 a menos. Cada contrato tem taxa, prazo e tarifas próprios; a conta usa médias de mercado e não é recomendação financeira.
6. Teste estatístico (permutação em Python, 10.000 sorteios): a taxa média do rotativo foi 15,05% ao mês em 2023 e 15,10% de jan/2024 a out/2026 (+0,05 ponto percentual). Se os meses fossem embaralhados ao acaso entre os dois períodos, uma diferença desse tamanho ou maior apareceria com chance 0,52, então os dados não mostram queda da taxa depois do teto. No cheque especial, de 11,37% ao mês em 2019 para 7,01% em 2021, a chance foi menor que 0,001. Meses vizinhos se parecem, por isso o valor é aproximado.
<!-- CONCLUSOES:FIM -->

![Cartão e cheque especial mês a mês](graficos/cartao_cheque_mensal.png)

![R$ 1.000 em 12 meses](graficos/divida_1000_12_meses.png)

![Diferença entre instituições](graficos/diferenca_entre_bancos.png)

## Dados

- **Fonte 1:** Banco Central do Brasil, [Sistema Gerenciador de Séries Temporais (SGS)](https://www3.bcb.gov.br/sgspub/), taxa média de juros das operações de crédito com recursos livres, pessoa física, por modalidade. Baixado pela API `api.bcb.gov.br/dados/serie/bcdata.sgs.{código}/dados`.
- **Fonte 2:** Banco Central do Brasil, [Taxas de juros de operações de crédito por instituição financeira](https://dadosabertos.bcb.gov.br/dataset/taxas-de-juros-de-operacoes-de-credito), médias de 5 dias úteis, pela [API Olinda](https://olinda.bcb.gov.br/olinda/servico/taxaJuros/versao/v2/odata/).
- **Licença:** Open Data Commons Open Database License (ODbL), indicada no campo "Licença" de cada conjunto no Portal de Dados Abertos do BCB. Exemplos: [rotativo, % ao mês (25477)](https://dadosabertos.bcb.gov.br/dataset/25477-taxa-media-mensal-de-juros-das-operacoes-de-credito-com-recursos-livres---pessoas-fisicas---c), [rotativo, % ao ano (22022)](https://dadosabertos.bcb.gov.br/dataset/22022-taxa-media-de-juros-das-operacoes-de-credito-com-recursos-livres---pessoas-fisicas---cartao-d) e [taxas por instituição](https://dadosabertos.bcb.gov.br/dataset/taxas-de-juros-de-operacoes-de-credito). A ODbL permite usar e compartilhar com crédito à fonte.
- **Séries usadas** (códigos conferidos no catálogo do Portal de Dados Abertos do BCB):

| Modalidade | % ao mês | % ao ano |
|---|---|---|
| Cartão de crédito rotativo | 25477 | 22022 |
| Cartão de crédito parcelado | 25478 | 22023 |
| Cheque especial | 25463 | 20741 |
| Crédito pessoal não consignado | 25464 | 20742 |
| Consignado trabalhador do setor privado | 25466 | 20744 |
| Consignado servidor público | 25467 | 20745 |
| Consignado aposentado e pensionista do INSS | 25468 | 20746 |
| Financiamento de veículos (aquisição) | 25471 | 20749 |
| Total pessoa física, recursos livres (só referência) | 25462 | 20740 |

- **Período:** mar/2011 (primeiro mês em que todas as séries existem) a out/2026 (último mês publicado quando a base foi montada), 188 meses. Base por instituição: janela de 16/11/2026 a 23/11/2026, 8 modalidades de pessoa física, taxas prefixadas.
- **Regras citadas:** [Lei 14.690/2023, art. 28](https://www.planalto.gov.br/ccivil_03/_ato2023-2026/2023/lei/l14690.htm) (juros e encargos do rotativo e do parcelamento da fatura limitados ao valor original da dívida; em vigor desde 3/1/2024, conforme o [governo federal](https://www.gov.br/secom/pt-br/acompanhe-a-secom/noticias/2024/01/novo-teto-de-juros-do-cartao-de-credito-passa-a-valer-a-partir-desta-quarta)) e [Resolução CMN 4.765/2019](https://normativos.bcb.gov.br/Lists/Normativos/Attachments/50875/Res_4765_v2_P.pdf) (cheque especial de pessoa física limitado a 8% ao mês, desde 6/1/2020 para contratos novos).

A base bruta fica fora do repositório (pasta `dados/`). O script baixa tudo de novo se ela não existir.

## O que foi feito

1. **Download** das 18 séries do SGS e da janela por instituição, com período fixo para o resultado não mudar quando sair mês novo.
2. **Conferência:** meses faltando, repetidos, vazios ou negativos (nenhum), e se a taxa ao ano bate com a taxa ao mês capitalizada por 12 meses (diferença máxima de 0,28 ponto percentual, arredondamento do BCB). Na base por instituição: repetidas, negativas e taxas zero.
3. **Banco SQLite** com três tabelas (`modalidades`, `taxas`, `taxas_if`) e **9 consultas SQL comentadas** na pasta [`sql/`](sql/):
   - `00_visao_geral.sql`: cobertura de cada série
   - `01_ranking_modalidades.sql`: ranking pela taxa ao ano, com `RANK() OVER`
   - `02_divida_1000.sql`: R$ 1.000 em 12 meses com juros compostos (`POWER`) e o teto da lei
   - `03_cartao_por_ano.sql`: média anual do cartão e do cheque especial
   - `04_rotativo_antes_depois.sql`: rotativo em 2023, 2024 e nos últimos 12 meses
   - `05_historico_mensal.sql`: série mensal para gráfico e painel
   - `06_diferenca_entre_bancos.sql`: percentis entre instituições com CTE e função de janela
   - `07_dois_tetos.sql`: teto na taxa (cheque especial) contra teto no total cobrado (rotativo)
   - `08_taxas_por_instituicao.sql`: taxa de cada instituição, sem nome, com posição na fila (`ROW_NUMBER`) e quartil (`NTILE`), para o gráfico de pontos do painel
4. **Estatística em Python:** teste de permutação da taxa do rotativo antes e depois do teto (detalhes abaixo).
5. **Gráficos** em [`graficos/`](graficos/) com matplotlib e um **painel interativo** em `painel.html`, gerado pelo script a partir de `painel_modelo.html` com os dados agregados embutidos (também em `resultados/painel_dados.json`). O painel tem ranking, simulador de dívida com e sem o teto da lei, a série mês a mês com o início de cada teto e um gráfico de pontos com a taxa de cada instituição (sem nomes). Sem JavaScript, mostra os gráficos em PNG e os números.

## SQL em destaque

Trecho do `06_diferenca_entre_bancos.sql` (percentis por modalidade, já que o SQLite não tem `PERCENTILE_CONT`):

```sql
WITH ord AS (
    SELECT id, taxa_aa, taxa_am,
           ROW_NUMBER() OVER (PARTITION BY id ORDER BY taxa_aa) AS pos,
           COUNT(*)     OVER (PARTITION BY id)                  AS n
    FROM taxas_if
)
SELECT id, n,
    MAX(CASE WHEN pos = MAX(1, CAST(CEIL(0.10 * n) AS INT)) THEN taxa_aa END) AS p10,
    MAX(CASE WHEN pos = MAX(1, CAST(CEIL(0.50 * n) AS INT)) THEN taxa_aa END) AS mediana,
    MAX(CASE WHEN pos = MAX(1, CAST(CEIL(0.90 * n) AS INT)) THEN taxa_aa END) AS p90
FROM ord
GROUP BY id;
```

O `08_taxas_por_instituicao.sql` usa outras duas funções de janela, `ROW_NUMBER() OVER (PARTITION BY id ORDER BY taxa_aa, taxa_am)` para a posição de cada instituição na fila e `NTILE(4)` para o quartil.

## Estatística: o teto do cartão baixou a taxa?

O `analise.py` faz um teste de permutação em Python (numpy) com a taxa média mensal do rotativo: os 12 meses de 2023 contra os 34 meses de jan/2024 a out/2026. O que o resultado diz:

- A média foi **15,05% ao mês** em 2023 e **15,10%** depois do teto (+0,05 ponto percentual).
- O teste embaralha os meses entre os dois grupos 10.000 vezes. Em 52% dos embaralhamentos a diferença sorteada foi igual ou maior que a real (valor p de 0,52). A diferença tem o tamanho que o acaso produz, e os dados não mostram queda da taxa depois do teto.
- Para comparar, no cheque especial (teto na taxa) a média foi de 11,37% ao mês em 2019 para 7,01% em 2021, e a chance foi menor que 0,001.
- Cuidado: meses vizinhos se parecem e não são independentes, então o valor é aproximado. O teste mostra se houve mudança, não a causa.

Os números ficam em `resultados/numeros.json` (campos `est_*`).

## Cuidados nas contas

- **R$ 1.000 em 12 meses é ilustração.** Usa a taxa média do último mês, fixa por 12 meses, sem pagamento, IOF, multa, tarifas ou seguro. Na prática o rotativo só pode durar até a fatura seguinte, e depois a dívida vai para o parcelamento.
- **Teto do cartão.** A Lei 14.690/2023 limita juros e encargos do rotativo e do parcelamento da fatura a 100% do valor original. Por isso o gráfico mostra a dívida do cartão também com o teto (até R$ 2.000). A série "cartão parcelado" do BCB inclui também compras parceladas com juros, onde o teto da lei não se aplica do mesmo jeito.
- **Taxa média é média de mercado.** As séries do SGS são médias do mercado inteiro; a taxa de cada pessoa depende do banco, do prazo e do histórico dela.
- **Antes e depois não prova causa.** A comparação do rotativo e do cheque especial mostra o que mudou junto com cada regra, mas a Selic e outros fatores também mudaram no período. Por isso aparece ao lado o total de pessoa física como referência.
- **Médias anuais** são a média simples das taxas mensais de cada ano (todo mês pesa igual).
- **Base por instituição.** É uma janela de 5 dias úteis, só taxas prefixadas, e cada instituição entra uma vez por modalidade, sem peso pelo volume emprestado. Há taxas zero ou quase zero (promoções ou poucos contratos), por isso a comparação usa os percentis 10 e 90. No cheque especial, 16 das 31 instituições aparecem com taxa acima de 8% ao mês; a base não detalha como cada taxa foi calculada, então isso fica só como alerta, sem conclusão sobre o teto. Os nomes das instituições ficam de fora de propósito, porque o projeto mede a diferença e não indica banco.

## Como rodar

Precisa de Python 3.9 ou mais novo, com pandas e matplotlib, e do SQLite com funções matemáticas (vem no Python oficial recente):

```
python -m pip install pandas matplotlib
python -I analise.py
```

Na primeira vez o script baixa as séries para `dados/` (menos de 1 MB). O comando gera `resultados/`, `graficos/`, `painel.html`, a imagem `linkedin-imagem.png` e atualiza o bloco de conclusões deste README.

## Ferramentas

SQL (SQLite, CTE e funções de janela), Python, pandas, numpy (teste de permutação), matplotlib, API do Banco Central (SGS e Olinda/OData).
