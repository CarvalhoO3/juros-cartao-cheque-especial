# Rotativo do cartão a 446,0% ao ano: uma nota sobre juros de pessoa física

[English version](README.en.md)

O teto de juros do cartão, em vigor desde janeiro de 2024, baixou a taxa do rotativo? Nos dados do Banco Central, não dá para ver queda. A média mensal de jan/2024 a out/2026 ficou +0,05 ponto percentual acima da de 2023, com intervalo de 95% de -0,13 a +0,20 ponto e valor p de 0,52.

Em out/2026 o rotativo do cartão cobrou em média **446,0% ao ano** (15,19% ao mês; entre 429,4% e 451,6% ao ano nos 12 meses até ali), 19,1 vezes a taxa do consignado para aposentado e pensionista do INSS (23,3% ao ano), a mais barata da lista do Banco Central. Logo atrás vêm o cartão parcelado (194,7%), o cheque especial (136,1%) e o crédito pessoal não consignado (113,8%). O [painel](https://carvalhoo3.github.io/juros-cartao-cheque-especial/painel.html) tem o ranking, um simulador de dívida com e sem o teto da lei e a taxa de cada instituição, sem nomes.

![Taxa média de juros por modalidade](graficos/ranking_taxas.png)

São dados históricos do Banco Central; nada aqui é recomendação de investimento, de banco ou conselho financeiro para um caso específico.

## O teto limitou a dívida; a taxa média não caiu

R$ 1.000 parados 12 meses na taxa média do rotativo virariam R$ 5.457, na conta de juros compostos sem pagamento. A [Lei 14.690/2023, art. 28, § 1º](https://www.planalto.gov.br/ccivil_03/_ato2023-2026/2023/lei/l14690.htm), a regra que vale quando não há limite aprovado por autorregulação e que está em vigor desde 3/1/2024 ([governo federal](https://www.gov.br/secom/pt-br/acompanhe-a-secom/noticias/2024/01/novo-teto-de-juros-do-cartao-de-credito-passa-a-valer-a-partir-desta-quarta)), limita juros e encargos do rotativo e do parcelamento da fatura ao valor original, então essa dívida para em R$ 2.000. A lei mexe no total cobrado. A taxa média ficou na mesma faixa: 438,0% ao ano em 2023, 430,1% em 2024 e 441,2% nos últimos 12 meses (+0,7% contra 2023). Como referência, na mesma comparação a taxa média de toda a pessoa física subiu +9,1%, de 56,6% para 61,7% ao ano.

Para ver se essa diferença era mais que barulho, fiz um teste de permutação em numpy com a taxa média mensal: os 12 meses de 2023 (15,05% ao mês) contra os 34 meses de jan/2024 a out/2026 (15,10%). Embaralhando os meses entre os dois grupos 10.000 vezes, uma diferença igual ou maior que a real apareceu em 52% dos sorteios (valor p de 0,52). Para o tamanho da diferença, sorteei com reposição pedaços de 3 meses seguidos dentro de cada período (bootstrap em blocos, 10.000 vezes): o intervalo de 95% vai de -0,13 a +0,20 ponto percentual ao mês, e inclui o zero. Os dados não mostram queda. Com os juros em geral subindo e a Selic mudando no mesmo período, o rotativo parado também é compatível com o teto ter segurado a taxa; a comparação de antes e depois não separa uma coisa da outra.

No cheque especial o teto é na própria taxa, 8% ao mês desde 6/1/2020 para contratos novos ([Resolução CMN 4.765/2019](https://normativos.bcb.gov.br/Lists/Normativos/Attachments/50875/Res_4765_v2_P.pdf)). Lá a média caiu de 264,0% ao ano em 2019 para 125,5% em 2021 (-52,5%), a média mensal não passou de 7,80% desde jun/2020, e o mesmo teste deu 11,37% contra 7,01% ao mês (diferença com intervalo de 95% de -4,57 a -4,17 ponto), com chance menor que 0,001. A queda coincide com o teto e também com a Selic mais baixa do período; a comparação de antes e depois não separa uma coisa da outra. Nos dois testes, meses vizinhos se parecem, então o valor p é aproximado.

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

## Escolhas que fiz no caminho

Fixei o período (mar/2011 a out/2026) e a janela da base por instituição dentro do `analise.py`. Assim, quem rodar de novo daqui a um ano chega nos mesmos números, mesmo com o BCB publicando meses novos.

Para o teto do cartão comparei 2023 inteiro com todos os meses de jan/2024 em diante, em vez de só 2023 contra 2024, para usar tudo o que existe depois da lei. Fiz a conta na taxa ao mês, porque a taxa ao ano é a mesma informação capitalizada e só aumenta a escala.

Com 12 meses de um lado e 34 do outro, preferi o teste de permutação a um teste t, para não supor distribuição normal. Meses vizinhos se parecem, e um bootstrap mês a mês daria um intervalo estreito demais; por isso sorteei blocos de 3 meses. O tamanho 3 foi escolha minha e não testei outros.

Na base por instituição troquei mínimo e máximo pelos percentis 10 e 90, porque há taxas zero ou quase zero que distorceriam a faixa. E deixei os nomes de fora: o projeto mede a diferença entre instituições e não aponta banco.

O que não funcionou de primeira: o filtro da API Olinda. O `$filter` não aceita `+` no lugar do espaço, e precisei trocar por `%20`.

## Onde esta nota para

- O antes e depois do cheque especial e o do rotativo não separam o teto da Selic. O próximo passo seria uma série de tempo interrompida com a Selic e a taxa total de pessoa física como controle.
- A base por instituição dá o mesmo peso a um banco grande e a uma financeira pequena. Pesar pelo volume emprestado pede outra fonte do BCB.
- Uma janela de 5 dias úteis é uma foto. Repetir a coleta em vários meses mostraria se as mesmas instituições ficam nas pontas.
- Testar blocos de 2, 6 e 12 meses no bootstrap, para ver quanto o intervalo depende dessa escolha.

## Fonte

Banco Central do Brasil. As taxas médias de pessoa física com recursos livres vêm do [SGS](https://www3.bcb.gov.br/sgspub/), pela API `api.bcb.gov.br/dados/serie/bcdata.sgs.{código}/dados`, de mar/2011 (primeiro mês com todas as séries) a out/2026, 188 meses. Códigos (% ao mês / % ao ano): rotativo 25477/22022, parcelado 25478/22023, cheque especial 25463/20741, pessoal não consignado 25464/20742, consignado privado 25466/20744, consignado servidor público 25467/20745, consignado INSS 25468/20746, veículos 25471/20749 e total pessoa física 25462/20740, só como referência. A taxa por instituição vem do conjunto [Taxas de juros de operações de crédito por instituição financeira](https://dadosabertos.bcb.gov.br/dataset/taxas-de-juros-de-operacoes-de-credito), pela [API Olinda](https://olinda.bcb.gov.br/olinda/servico/taxaJuros/versao/v2/odata/): médias de 5 dias úteis, 8 modalidades de pessoa física, taxas prefixadas.

Licença: Open Data Commons Open Database License (ODbL), indicada no campo "Licença" de cada conjunto no Portal de Dados Abertos do BCB, por exemplo [rotativo % ao mês](https://dadosabertos.bcb.gov.br/dataset/25477-taxa-media-mensal-de-juros-das-operacoes-de-credito-com-recursos-livres---pessoas-fisicas---c), [rotativo % ao ano](https://dadosabertos.bcb.gov.br/dataset/22022-taxa-media-de-juros-das-operacoes-de-credito-com-recursos-livres---pessoas-fisicas---cartao-d) e [taxas por instituição](https://dadosabertos.bcb.gov.br/dataset/taxas-de-juros-de-operacoes-de-credito). Permite usar e compartilhar com crédito à fonte.

O código deste repositório está sob a [licença MIT](LICENSE).

O script confere meses faltando, repetidos, vazios ou negativos (nenhum) e se a taxa ao ano bate com a ao mês capitalizada por 12 meses (diferença máxima de 0,28 ponto percentual, arredondamento do BCB).

## Para gerar de novo

```
python -m pip install pandas matplotlib
python -I analise.py
```

Na primeira vez as séries vão para `dados/` (menos de 1 MB, fora do git). Saem `resultados/` (CSVs, `numeros.json`, `conclusoes.md`, `painel_dados.json`), `graficos/` e o `painel.html`, montado a partir de `painel_modelo.html`. Usei SQL no SQLite (CTE e funções de janela), Python com pandas, numpy e matplotlib, e HTML, CSS e JavaScript no painel.
