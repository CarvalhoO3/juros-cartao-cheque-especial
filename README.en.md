# How much does it cost to owe on a credit card or an overdraft in Brazil?

[Versão em português](README.md)

**Question:** how much interest do Brazilian consumers pay on revolving credit card debt and on overdrafts, compared with other kinds of personal credit?

**Answer:** in Oct/2026 revolving credit card debt cost on average **446.0% a year**, 19.1 times the rate of payroll loans for retirees (INSS). In an illustration, BRL 1,000 left unpaid for 12 months at that rate would become BRL 5,457; the cap set by Law 14.690/2023 limits that debt to BRL 2,000.

**[Open the dashboard](https://carvalhoo3.github.io/juros-cartao-cheque-especial/painel.html)** (in Portuguese)

![Average interest rate per year by type of credit](graficos/ranking_taxas.png)

Analysis of historical data from the Central Bank of Brazil. It is not investment advice nor a recommendation of any bank or product.

## What else the data shows

- **The card cap did not lower the rate.** Revolving card rates averaged 438.0% a year in 2023 and 441.2% in the last 12 months (+0.7%). The law caps the total interest charged (100% of the original debt), not the rate.
- **A statistical test agrees.** A permutation test in Python (10,000 shuffles) compared the monthly revolving rate in 2023 (15.05% a month) with Jan/2024 to Oct/2026 (15.10%). A gap that size shows up by chance with probability 0.52, so the data show no drop after the cap. Neighbouring months are alike, so the value is approximate.
- **The overdraft cap did.** For overdrafts the cap is on the rate itself (8% a month since 2020): the average went from 264.0% a year in 2019 to 125.5% in 2021 (-52.5%). A before and after comparison shows what changed, not the cause.
- **Rates vary a lot between institutions.** In revolving card debt, the cheapest 10% charged up to 125.0% a year and the most expensive 10% charged 885.1% or more (62 institutions, 16/11/2026 to 23/11/2026).

## Data

- Central Bank of Brazil: [SGS time series](https://www3.bcb.gov.br/sgspub/) (average rates for individuals by type of credit, monthly and yearly, Mar/2011 to Oct/2026) and [interest rates by financial institution](https://dadosabertos.bcb.gov.br/dataset/taxas-de-juros-de-operacoes-de-credito) (Olinda API).
- License: Open Data Commons Open Database License (ODbL), as stated on each dataset page of the Central Bank open data portal.

## How it was built

Python downloads and checks the series, loads them into SQLite and answers each question with commented SQL queries in [`sql/`](sql/), using CTEs and window functions (`ROW_NUMBER`, `COUNT OVER`, `NTILE`). The same script writes the charts, `resultados/numeros.json` and the interactive dashboard, which includes a debt simulator with and without the legal cap.

## How to run

```
python -m pip install pandas matplotlib
python -I analise.py
```

Tools: SQL (SQLite), Python, pandas, numpy, matplotlib, HTML, CSS and JavaScript.
