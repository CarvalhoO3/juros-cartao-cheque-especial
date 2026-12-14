-- Pergunta: o que tem na base? Uma linha por modalidade com o período coberto,
-- a quantidade de meses e se falta algum valor. Serve de conferência antes das contas.
-- taxas: uma linha por modalidade e mês, com a taxa ao mês e ao ano (séries SGS do BCB).
SELECT
    m.ordem,
    m.nome                                  AS modalidade,
    m.cod_am                                AS serie_sgs_ao_mes,
    m.cod_aa                                AS serie_sgs_ao_ano,
    MIN(t.mes)                              AS primeiro_mes,
    MAX(t.mes)                              AS ultimo_mes,
    COUNT(*)                                AS meses,
    SUM(t.taxa_am IS NULL OR t.taxa_aa IS NULL) AS meses_sem_valor,
    (SELECT COUNT(*) FROM taxas_if f WHERE f.id = m.id) AS instituicoes_na_janela
FROM modalidades m
JOIN taxas t ON t.id = m.id
GROUP BY m.id
ORDER BY m.ordem;
