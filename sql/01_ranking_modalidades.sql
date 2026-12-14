-- Pergunta: qual modalidade de crédito para pessoa física cobra mais juros?
-- Ranking pela taxa média ao ano do último mês publicado, com a média dos
-- últimos 12 meses ao lado (menos sensível a um mês fora da curva).
-- "vezes_consignado_inss" compara cada taxa anual com a do consignado do INSS,
-- a mais barata da lista.
-- O total de pessoa física (recursos livres) entra só como referência, fora do ranking.
WITH ultimo AS (SELECT MAX(mes) AS mes FROM taxas),
doze AS (
    SELECT t.id, AVG(t.taxa_aa) AS media_12m_aa
    FROM taxas t, ultimo u
    WHERE t.mes > strftime('%Y-%m', date(u.mes || '-01', '-12 months'))
    GROUP BY t.id
),
atual AS (
    SELECT t.id, t.taxa_am, t.taxa_aa
    FROM taxas t JOIN ultimo u ON t.mes = u.mes
)
SELECT
    RANK() OVER (ORDER BY a.taxa_aa DESC)            AS posicao,
    m.nome                                           AS modalidade,
    (SELECT mes FROM ultimo)                         AS mes,
    a.taxa_am                                        AS taxa_ao_mes,
    a.taxa_aa                                        AS taxa_ao_ano,
    ROUND(d.media_12m_aa, 2)                         AS media_12_meses_ao_ano,
    ROUND(a.taxa_aa / (SELECT x.taxa_aa FROM atual x WHERE x.id = 'consig_inss'), 1)
                                                     AS vezes_consignado_inss
FROM atual a
JOIN modalidades m ON m.id = a.id
JOIN doze d ON d.id = a.id
WHERE m.referencia = 0
ORDER BY a.taxa_aa DESC;
