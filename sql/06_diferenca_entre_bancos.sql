-- Pergunta: na mesma modalidade, quanto a taxa muda de uma instituição para outra?
-- Base: "Taxas de juros por instituição financeira" do BCB, uma janela de 5 dias úteis
-- (a mais recente quando a base foi montada). Uma linha por instituição e modalidade.
-- Percentis pelo método da posição mais próxima: posição = teto(p * n).
-- P10 e P90 deixam de fora as pontas, onde há instituições com taxa quase zero
-- (promoções, poucos contratos) ou muito alta.
-- Os nomes das instituições não aparecem: o objetivo é medir a diferença, não indicar banco.
-- "acima_de_8_ao_mes" conta instituições com taxa ao mês acima de 8% (o teto do cheque
-- especial). A base não detalha como cada taxa foi calculada, então é só um alerta.
WITH ord AS (
    SELECT id, taxa_aa, taxa_am,
           ROW_NUMBER() OVER (PARTITION BY id ORDER BY taxa_aa) AS pos,
           COUNT(*)     OVER (PARTITION BY id)                  AS n
    FROM taxas_if
),
pct AS (
    SELECT id, n,
        MIN(taxa_aa)                                                   AS minima,
        MAX(CASE WHEN pos = MAX(1, CAST(CEIL(0.10 * n) AS INT)) THEN taxa_aa END) AS p10,
        MAX(CASE WHEN pos = MAX(1, CAST(CEIL(0.25 * n) AS INT)) THEN taxa_aa END) AS p25,
        MAX(CASE WHEN pos = MAX(1, CAST(CEIL(0.50 * n) AS INT)) THEN taxa_aa END) AS mediana,
        MAX(CASE WHEN pos = MAX(1, CAST(CEIL(0.75 * n) AS INT)) THEN taxa_aa END) AS p75,
        MAX(CASE WHEN pos = MAX(1, CAST(CEIL(0.90 * n) AS INT)) THEN taxa_aa END) AS p90,
        MAX(taxa_aa)                                                   AS maxima,
        SUM(taxa_am > 8)                                               AS acima_de_8_ao_mes
    FROM ord
    GROUP BY id
)
SELECT
    m.nome                                   AS modalidade,
    (SELECT MIN(inicio) FROM taxas_if) || ' a ' || (SELECT MIN(fim) FROM taxas_if) AS janela,
    p.n                                      AS instituicoes,
    p.minima, p.p10, p.p25, p.mediana, p.p75, p.p90, p.maxima,
    ROUND(p.p90 - p.p10, 2)                  AS distancia_p90_p10_pp,
    ROUND(p.p90 / NULLIF(p.p10, 0), 1)       AS p90_sobre_p10,
    p.acima_de_8_ao_mes
FROM pct p
JOIN modalidades m ON m.id = p.id
ORDER BY p.mediana DESC;
