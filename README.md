# Rotativo do cartão a 446,0% ao ano: uma nota sobre juros de pessoa física

[English version](README.en.md)

Em out/2026 o rotativo do cartão cobrou em média **446,0% ao ano** (15,19% ao mês), 19,1 vezes a taxa do consignado para aposentado e pensionista do INSS (23,3% ao ano), a mais barata da lista do Banco Central. Logo atrás vêm o cartão parcelado (194,7%), o cheque especial (136,1%) e o crédito pessoal não consignado (113,8%). O [painel](https://carvalhoo3.github.io/juros-cartao-cheque-especial/painel.html) tem o ranking, um simulador de dívida com e sem o teto da lei e a taxa de cada instituição, sem nomes.

![Taxa média de juros por modalidade](graficos/ranking_taxas.png)

São dados históricos do Banco Central; nada aqui é recomendação de investimento, de banco ou conselho financeiro para um caso específico.

## O teto limitou a dívida; a taxa média não caiu

R$ 1.000 parados 12 meses na taxa média do rotativo virariam R$ 5.457, na conta de juros compostos sem pagamento. A [Lei 14.690/2023, art. 28](https://www.planalto.gov.br/ccivil_03/_ato2023-2026/2023/lei/l14690.htm), em vigor desde 3/1/2024 ([governo federal](https://www.gov.br/secom/pt-br/acompanhe-a-secom/noticias/2024/01/novo-teto-de-juros-do-cartao-de-credito-passa-a-valer-a-partir-desta-quarta)), limita juros e encargos do rotativo e do parcelamento da fatura ao valor original, então essa dívida para em R$ 2.000. A lei mexe no total cobrado. A taxa média ficou na mesma faixa: 438,0% ao ano em 2023, 430,1% em 2024 e 441,2% nos últimos 12 meses (+0,7% contra 2023).

Para ver se essa diferença era mais que barulho, fiz um teste de permutação em numpy com a taxa média mensal: os 12 meses de 2023 (15,05% ao mês) contra os 34 meses de jan/2024 a out/2026 (15,10%). Embaralhando os meses entre os dois grupos 10.000 vezes, uma diferença igual ou maior que a real apareceu em 52% dos sorteios (valor p de 0,52). Os dados não mostram queda, o que também não prova que o teto não teve efeito nenhum.

No cheque especial o teto é na própria taxa, 8% ao mês desde 6/1/2020 para contratos novos ([Resolução CMN 4.765/2019](https://normativos.bcb.gov.br/Lists/Normativos/Attachments/50875/Res_4765_v2_P.pdf)). Lá a média caiu de 264,0% ao ano em 2019 para 125,5% em 2021 (-52,5%), a média mensal não passou de 7,80% desde jun/2020, e o mesmo teste deu 11,37% contra 7,01% ao mês, com chance menor que 0,001. A queda coincide com o teto e também com a Selic mais baixa do período; a comparação de antes e depois não separa uma coisa da outra. Nos dois testes, meses vizinhos se parecem, então o valor p é aproximado.

![Cartão e cheque especial mês a mês](graficos/cartao_cheque_mensal.png)

## De uma instituição para outra

Na janela de 16/11/2026 a 23/11/2026, entre as 62 instituições que informaram taxa de rotativo, as 10% mais baratas cobravam até 125,0% ao ano e as 10% mais caras 885,1% ou mais (mediana de 442,8%). No cheque especial a faixa do percentil 10 ao 90 foi de 40,3% a 159,9%; no crédito pessoal não consignado, de 23,8% a 358,0%; no consignado do INSS, só de 20,6% a 25,1%.

O SQLite não tem `PERCENTILE_CONT`, então os percentis saem de uma CTE com `ROW_NUMBER` e `COUNT` em janela ([`sql/06_diferenca_entre_bancos.sql`](sql/06_diferenca_entre_bancos.sql), trecho):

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

As outras 8 consultas estão em [`sql/`](sql/); a `08_taxas_por_instituicao.sql` usa ainda `NTILE(4)` para o quartil de cada instituição no gráfico de pontos do painel.

## Para quem cuida de orçamento ou atende gente endividada

Na taxa média, cada mês no rotativo custa 15,19% do valor devido e no cheque especial 7,42%: dá para tratar os dois como emergência de poucos dias. Na mesma ilustração de R$ 1.000 por 12 meses, trocar o cheque especial pelo crédito pessoal não consignado na taxa média tira R$ 222 de juros, e pelo consignado do INSS, R$ 1.128; o custo efetivo total do contrato, com tarifas e IOF, é o número a comparar. E a faixa entre instituições mostra que pesquisar mais de uma muda a conta.

## Ressalvas

- R$ 1.000 em 12 meses é ilustração: taxa do último mês, fixa, sem pagamento, IOF, multa, tarifa ou seguro. Na prática o rotativo dura até a fatura seguinte e depois vira parcelamento.
- A série "cartão parcelado" do BCB inclui compras parceladas com juros, onde o teto da lei não vale do mesmo jeito.
- As séries do SGS são médias do mercado inteiro; a taxa de cada pessoa depende do banco, do prazo e do histórico dela.
- Médias anuais são a média simples dos meses do ano.
- A base por instituição cobre 5 dias úteis, só taxas prefixadas, uma linha por instituição e modalidade, sem peso pelo volume emprestado. Há taxas zero ou quase zero, por isso a comparação usa os percentis 10 e 90. No cheque especial, 16 das 31 instituições aparecem acima de 8% ao mês; a base não diz como cada taxa foi calculada, então isso fica como alerta, sem conclusão sobre o teto. Os nomes ficam de fora de propósito: o projeto mede a diferença e não indica banco.

## Fonte

Banco Central do Brasil. As taxas médias de pessoa física com recursos livres vêm do [SGS](https://www3.bcb.gov.br/sgspub/), pela API `api.bcb.gov.br/dados/serie/bcdata.sgs.{código}/dados`, de mar/2011 (primeiro mês com todas as séries) a out/2026, 188 meses. Códigos (% ao mês / % ao ano): rotativo 25477/22022, parcelado 25478/22023, cheque especial 25463/20741, pessoal não consignado 25464/20742, consignado privado 25466/20744, consignado servidor público 25467/20745, consignado INSS 25468/20746, veículos 25471/20749 e total pessoa física 25462/20740, só como referência. A taxa por instituição vem do conjunto [Taxas de juros de operações de crédito por instituição financeira](https://dadosabertos.bcb.gov.br/dataset/taxas-de-juros-de-operacoes-de-credito), pela [API Olinda](https://olinda.bcb.gov.br/olinda/servico/taxaJuros/versao/v2/odata/): médias de 5 dias úteis, 8 modalidades de pessoa física, taxas prefixadas.

Licença: Open Data Commons Open Database License (ODbL), indicada no campo "Licença" de cada conjunto no Portal de Dados Abertos do BCB, por exemplo [rotativo % ao mês](https://dadosabertos.bcb.gov.br/dataset/25477-taxa-media-mensal-de-juros-das-operacoes-de-credito-com-recursos-livres---pessoas-fisicas---c), [rotativo % ao ano](https://dadosabertos.bcb.gov.br/dataset/22022-taxa-media-de-juros-das-operacoes-de-credito-com-recursos-livres---pessoas-fisicas---cartao-d) e [taxas por instituição](https://dadosabertos.bcb.gov.br/dataset/taxas-de-juros-de-operacoes-de-credito). Permite usar e compartilhar com crédito à fonte.

O script confere meses faltando, repetidos, vazios ou negativos (nenhum) e se a taxa ao ano bate com a ao mês capitalizada por 12 meses (diferença máxima de 0,28 ponto percentual, arredondamento do BCB).

## Para gerar de novo

```
python -m pip install pandas matplotlib
python -I analise.py
```

Na primeira vez as séries vão para `dados/` (menos de 1 MB, fora do git). Saem `resultados/` (CSVs, `numeros.json`, `conclusoes.md`, `painel_dados.json`), `graficos/` e o `painel.html`, montado a partir de `painel_modelo.html`. Usei SQL no SQLite (CTE e funções de janela), Python com pandas, numpy e matplotlib, e HTML, CSS e JavaScript no painel.
