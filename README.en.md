# Revolving credit card debt at 446.0% a year: a note on consumer interest rates in Brazil

[Versão em português](README.md)

In Oct/2026 revolving credit card debt cost on average **446.0% a year**, 19.1 times the rate of payroll loans for retirees (INSS), the cheapest type on the Central Bank list. The [dashboard](https://carvalhoo3.github.io/juros-cartao-cheque-especial/painel.html) (in Portuguese) has the ranking, a debt simulator with and without the legal cap, and the rate of each institution, without names.

![Average interest rate per year by type of credit](graficos/ranking_taxas.png)

Historical data from the Central Bank of Brazil; not investment advice nor a recommendation of any bank or product.

## The cap limited the debt; the average rate did not fall

BRL 1,000 left unpaid for 12 months at the average revolving rate would become BRL 5,457. Law 14.690/2023 caps interest and charges at 100% of the original debt, so that debt stops at BRL 2,000. The rate itself barely moved: 438.0% a year in 2023 and 441.2% in the last 12 months (+0.7%). A permutation test in numpy (10,000 shuffles) compared 2023 (15.05% a month) with Jan/2024 to Oct/2026 (15.10%): p = 0.52, so the data show no drop.

For overdrafts the cap is on the rate itself (8% a month since 2020). The average went from 264.0% a year in 2019 to 125.5% in 2021 (-52.5%), with p below 0.001, at the same time as a lower policy rate (Selic), so the comparison does not isolate the cap. Neighbouring months are alike, so both p-values are approximate.

## Between institutions

In revolving debt (62 institutions, 16/11/2026 to 23/11/2026) the cheapest 10% charged up to 125.0% a year and the most expensive 10% charged 885.1% or more. Percentiles come from a CTE with `ROW_NUMBER` and `COUNT` window functions in [`sql/06_diferenca_entre_bancos.sql`](sql/06_diferenca_entre_bancos.sql).

## Source

Central Bank of Brazil: [SGS time series](https://www3.bcb.gov.br/sgspub/) (Mar/2011 to Oct/2026) and [interest rates by financial institution](https://dadosabertos.bcb.gov.br/dataset/taxas-de-juros-de-operacoes-de-credito) (Olinda API). License: Open Data Commons Open Database License (ODbL), as stated on each dataset page of the Central Bank open data portal.

## Run it again

```
python -m pip install pandas matplotlib
python -I analise.py
```

Built with SQL (SQLite), Python, pandas, numpy, matplotlib, HTML, CSS and JavaScript.
