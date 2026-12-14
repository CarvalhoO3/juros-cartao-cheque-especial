-- Pergunta: quanto vira uma dívida de R$ 1.000 depois de 12 meses em cada modalidade?
-- ILUSTRAÇÃO: juros compostos pela taxa ao mês do último mês publicado, mantida por
-- 12 meses, sem nenhum pagamento, sem IOF, tarifas, seguros ou multa por atraso.
--   valor_12_meses = 1000 * (1 + taxa_ao_mes/100) ^ 12
-- Na vida real o rotativo só pode durar até a fatura seguinte (depois vira parcelamento)
-- e a Lei 14.690/2023 (art. 28) limita juros e encargos do rotativo e do parcelamento
-- da fatura a 100% do valor original. Por isso a coluna "com_teto_da_lei" corta a
-- dívida do cartão em R$ 2.000 (R$ 1.000 + no máximo R$ 1.000 de juros e encargos).
-- "a_mais_que_consignado_inss" = quanto se paga a mais que no consignado do INSS.
WITH ultimo AS (SELECT MAX(mes) AS mes FROM taxas),
conta AS (
    SELECT
        m.id, m.nome, m.ordem, t.taxa_am,
        1000 * POWER(1 + t.taxa_am / 100.0, 12) AS valor_12m
    FROM taxas t
    JOIN ultimo u ON t.mes = u.mes
    JOIN modalidades m ON m.id = t.id
    WHERE m.referencia = 0
)
SELECT
    c.nome                                          AS modalidade,
    c.taxa_am                                       AS taxa_ao_mes,
    ROUND(c.valor_12m, 2)                           AS valor_12_meses,
    ROUND(c.valor_12m - 1000, 2)                    AS juros_12_meses,
    CASE WHEN c.id IN ('rotativo', 'parcelado')
         THEN ROUND(MIN(c.valor_12m, 2000), 2) END  AS com_teto_da_lei,
    ROUND(c.valor_12m - (SELECT valor_12m FROM conta WHERE id = 'consig_inss'), 2)
                                                    AS a_mais_que_consignado_inss
FROM conta c
ORDER BY c.valor_12m DESC;
