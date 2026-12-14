-- Pergunta: o que aconteceu com a taxa do rotativo depois do teto de juros?
-- O teto da Lei 14.690/2023 vale desde 3/1/2024. Comparo três janelas de 12 meses:
--   antes    = jan a dez de 2023 (último ano inteiro sem o teto)
--   1º ano   = jan a dez de 2024
--   recente  = os 12 meses mais recentes da base
-- Mesma conta para o parcelado e para o total de pessoa física, como comparação:
-- se tudo caiu junto, a queda não pode ser atribuída só à lei.
-- É uma comparação de médias antes e depois, não prova causa.
WITH ultimo AS (SELECT MAX(mes) AS mes FROM taxas),
janelas AS (
    SELECT 'antes (2023)' AS janela, 1 AS ordem_j, '2023-01' AS ini, '2023-12' AS fim
    UNION ALL SELECT '1º ano do teto (2024)', 2, '2024-01', '2024-12'
    UNION ALL SELECT 'últimos 12 meses', 3,
        strftime('%Y-%m', date((SELECT mes FROM ultimo) || '-01', '-11 months')),
        (SELECT mes FROM ultimo)
),
medias AS (
    SELECT j.janela, j.ordem_j, j.ini, j.fim, m.id, m.nome, m.ordem,
           COUNT(*) AS meses, AVG(t.taxa_aa) AS media_aa, AVG(t.taxa_am) AS media_am
    FROM janelas j
    JOIN taxas t ON t.mes BETWEEN j.ini AND j.fim
    JOIN modalidades m ON m.id = t.id
    WHERE m.id IN ('rotativo', 'parcelado', 'pf_total')
    GROUP BY j.janela, m.id
)
SELECT
    x.nome                          AS modalidade,
    x.janela,
    x.ini || ' a ' || x.fim         AS meses_usados,
    x.meses,
    ROUND(x.media_am, 2)            AS media_ao_mes,
    ROUND(x.media_aa, 1)            AS media_ao_ano,
    ROUND(x.media_aa - a.media_aa, 1)                  AS diferenca_pp_vs_2023,
    ROUND(100.0 * (x.media_aa / a.media_aa - 1), 1)    AS variacao_pct_vs_2023
FROM medias x
JOIN medias a ON a.id = x.id AND a.ordem_j = 1
ORDER BY x.ordem, x.ordem_j;
