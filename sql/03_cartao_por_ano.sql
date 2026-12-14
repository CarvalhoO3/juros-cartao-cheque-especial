-- Pergunta: como as taxas do cartão e do cheque especial andaram ano a ano?
-- Média das taxas mensais ao ano em cada ano civil, de 2016 em diante.
-- O ano corrente pode estar incompleto: a coluna "meses" mostra quantos entraram.
SELECT
    substr(t.mes, 1, 4)          AS ano,
    m.nome                       AS modalidade,
    COUNT(*)                     AS meses,
    ROUND(AVG(t.taxa_aa), 1)     AS media_ao_ano,
    ROUND(MIN(t.taxa_aa), 1)     AS minima_ao_ano,
    ROUND(MAX(t.taxa_aa), 1)     AS maxima_ao_ano
FROM taxas t
JOIN modalidades m ON m.id = t.id
WHERE t.id IN ('rotativo', 'parcelado', 'cheque')
  AND t.mes >= '2016-01'
GROUP BY ano, m.id
ORDER BY ano, m.ordem;
