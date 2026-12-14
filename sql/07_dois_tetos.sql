-- Pergunta: um teto na TAXA e um teto no TOTAL cobrado mudam a taxa média do mesmo jeito?
-- Dois casos do crédito para pessoa física:
--   cheque especial: teto de 8% ao mês na taxa de juros (Resolução CMN 4.765/2019),
--     valendo desde 6/1/2020 para contratos novos e desde 1/6/2020 para os antigos.
--     Comparo 2019 (ano antes) com 2021 (primeiro ano inteiro depois da transição).
--   cartão rotativo: teto de juros e encargos em 100% do valor original da dívida
--     (Lei 14.690/2023, art. 28), valendo desde 3/1/2024. Comparo 2023 com 2024.
-- "maior_taxa_ao_mes_depois" = maior taxa média mensal desde o início do teto em diante.
WITH casos AS (
    SELECT 'cheque' AS id, 'teto na taxa (8% ao mês)' AS tipo_de_teto,
           '2019' AS ano_antes, '2021' AS ano_depois, '2020-06' AS mes_teto_total
    UNION ALL
    SELECT 'rotativo', 'teto no total cobrado (100% da dívida)', '2023', '2024', '2024-01'
)
SELECT
    m.nome                                                    AS modalidade,
    c.tipo_de_teto,
    c.ano_antes,
    ROUND((SELECT AVG(taxa_aa) FROM taxas t WHERE t.id = c.id AND substr(t.mes, 1, 4) = c.ano_antes), 1)
                                                              AS media_ao_ano_antes,
    c.ano_depois,
    ROUND((SELECT AVG(taxa_aa) FROM taxas t WHERE t.id = c.id AND substr(t.mes, 1, 4) = c.ano_depois), 1)
                                                              AS media_ao_ano_depois,
    ROUND(100.0 * ((SELECT AVG(taxa_aa) FROM taxas t WHERE t.id = c.id AND substr(t.mes, 1, 4) = c.ano_depois)
                 / (SELECT AVG(taxa_aa) FROM taxas t WHERE t.id = c.id AND substr(t.mes, 1, 4) = c.ano_antes) - 1), 1)
                                                              AS variacao_pct,
    (SELECT MAX(taxa_am) FROM taxas t WHERE t.id = c.id AND t.mes >= c.mes_teto_total)
                                                              AS maior_taxa_ao_mes_depois
FROM casos c
JOIN modalidades m ON m.id = c.id;
