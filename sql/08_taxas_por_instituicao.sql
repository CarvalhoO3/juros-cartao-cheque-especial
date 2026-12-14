-- Pergunta: como as taxas se espalham entre as instituições, dentro de cada modalidade?
-- Uma linha por instituição e modalidade, SEM nome nem CNPJ: só a taxa e a posição dela
-- na fila da modalidade (1 = a mais barata). Serve para o gráfico de pontos do painel.
-- "quartil" usa NTILE(4) para dizer em que quarto da fila a taxa está.
WITH fila AS (
    SELECT
        id,
        taxa_aa,
        taxa_am,
        ROW_NUMBER() OVER (PARTITION BY id ORDER BY taxa_aa, taxa_am) AS posicao,
        COUNT(*)     OVER (PARTITION BY id)                           AS instituicoes,
        NTILE(4)     OVER (PARTITION BY id ORDER BY taxa_aa, taxa_am) AS quartil
    FROM taxas_if
)
SELECT
    f.id,
    m.nome          AS modalidade,
    f.posicao,
    f.instituicoes,
    f.quartil,
    f.taxa_am       AS taxa_ao_mes,
    f.taxa_aa       AS taxa_ao_ano
FROM fila f
JOIN modalidades m ON m.id = f.id
ORDER BY m.ordem, f.posicao;
