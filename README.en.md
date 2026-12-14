# Did Brazil's credit card interest cap lower the revolving rate?

[Versão em português](README.md)

Short answer from Central Bank data: no drop shows up. Revolving credit card debt cost on average **446.0% a year** in Oct/2026 (15.19% a month; between 429.4% and 451.6% a year over the 12 months up to then). Comparing the monthly average of Jan/2024 to Oct/2026 with 2023, the difference is +0.05 percentage point, with a 95% interval from -0.13 to +0.20 and a permutation p-value of 0.52. Over the same comparison, the average rate across all personal credit rose +9.1% (from 56.6% to 61.7% a year), so a flat revolving rate does not show the cap had no effect.

The [dashboard](https://carvalhoo3.github.io/juros-cartao-cheque-especial/painel.html) (in Portuguese) has the ranking of credit types, a debt simulator with and without the legal cap, and the rate of each institution, without names.

![Average interest rate per year by type of credit](graficos/ranking_taxas.png)

Historical market averages only; not investment advice nor a recommendation of any bank or product.

## What the cap actually limits

Law 14.690/2023, art. 28, paragraph 1 (the fallback rule when no self-regulated limit is approved), in force since 3 Jan 2024, caps interest and charges on revolving and installment card debt at 100% of the original amount. It limits the total bill and leaves the rate free. BRL 1,000 left unpaid for 12 months at the average revolving rate would grow to BRL 5,457; under the cap it stops at BRL 2,000. The yearly average went from 438.0% in 2023 to 430.1% in 2024 and 441.2% in the last 12 months (+0.7% against 2023). As a reference, the average rate across all personal credit went from 56.6% to 61.7% a year (+9.1%) in the same comparison, and the policy rate (Selic) also moved, so this before and after comparison cannot tell whether the cap held the revolving rate down.

Overdrafts are a useful contrast, because there the cap is on the rate itself (8% a month for new contracts since 6 Jan 2020). The average fell from 264.0% a year in 2019 to 125.5% in 2021 (-52.5%): monthly means of 11.37% against 7.01%, a difference with a 95% interval of -4.57 to -4.17 points and p below 0.001. The policy rate (Selic) was also low in that period, so this before and after comparison cannot tell the two apart.

## How the numbers were tested

A permutation test in numpy shuffles the months of both periods 10,000 times and counts how often a gap at least as large as the real one appears. The 95% interval comes from a block bootstrap: blocks of 3 consecutive months resampled within each period, 10,000 times, because neighbouring months are alike and a month by month bootstrap would make the interval too narrow. Block size 3 was my choice and I have not tested others yet. For the same reason, both p-values are approximate.

## Spread between institutions, in SQL

In the week of 16/11/2026 to 23/11/2026, among 62 institutions reporting a revolving rate, the cheapest 10% charged up to 125.0% a year and the most expensive 10% charged 885.1% or more (median 442.8%). SQLite has no `PERCENTILE_CONT`, so the percentiles come from a CTE with `ROW_NUMBER` and `COUNT` window functions ([`sql/06_diferenca_entre_bancos.sql`](sql/06_diferenca_entre_bancos.sql)):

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

All 9 queries live in [`sql/`](sql/) and run inside `analise.py`.

## Choices I made

I fixed the period (Mar/2011 to Oct/2026) and the institution window in the script, so a rerun next year gives the same numbers. I compared 2023 with every month after the law instead of only 2024, to use all the post-cap data. I used the 10th and 90th percentiles instead of min and max because some institutions report rates of zero or close to zero. Institution names are left out on purpose: the project measures the spread and does not point to any bank. One thing failed at first: the Olinda API `$filter` rejects `+` as a space, and I had to send `%20`.

## Known gaps and next steps

The institution data covers 5 business days, fixed rates only, one row per institution and type, with no weight by loan volume. Market averages say nothing about any single person's rate, which depends on bank, term and credit history. The BRL 1,000 example assumes a fixed rate, no payments, no IOF tax and no fees. Next I would model the overdraft and revolving series as interrupted time series with the Selic and the total personal credit rate as controls, repeat the institution snapshot over several months, and check how the interval changes with other block sizes.

## Data and licence

Central Bank of Brazil: [SGS time series](https://www3.bcb.gov.br/sgspub/) through `api.bcb.gov.br/dados/serie/bcdata.sgs.{code}/dados` (Mar/2011 to Oct/2026, 188 months) and [interest rates by financial institution](https://dadosabertos.bcb.gov.br/dataset/taxas-de-juros-de-operacoes-de-credito) through the [Olinda API](https://olinda.bcb.gov.br/olinda/servico/taxaJuros/versao/v2/odata/). The data are under the Open Data Commons Open Database License (ODbL), as stated in the "Licença" field of each dataset on the Central Bank open data portal. The code is under the [MIT licence](LICENSE).

## Run it

```
python -m pip install pandas matplotlib
python -I analise.py
```

The first run downloads the series into `dados/` (under 1 MB, not versioned) and writes `resultados/`, `graficos/` and `painel.html`. Stack: SQL on SQLite, Python with pandas, numpy and matplotlib, and plain HTML, CSS and JavaScript for the dashboard.
