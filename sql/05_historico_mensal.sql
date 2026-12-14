-- Série mensal completa (taxa ao ano) de cada modalidade, para o gráfico de linha
-- e para o painel. Formato longo: uma linha por modalidade e mês.
SELECT m.id, m.nome AS modalidade, t.mes, t.taxa_am AS taxa_ao_mes, t.taxa_aa AS taxa_ao_ano
FROM taxas t
JOIN modalidades m ON m.id = t.id
ORDER BY m.ordem, t.mes;
