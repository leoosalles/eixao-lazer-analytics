USE ${hivevar:db};
-- Q01: categorias não exclusivas; uma publicação pode aparecer em mais de uma.
SELECT theme, COUNT(*) AS posts FROM posts LATERAL VIEW explode(split(themes,',')) t AS theme GROUP BY theme ORDER BY posts DESC, theme;
-- Q02: evolução temporal em UTC.
SELECT day_utc, COUNT(*) AS posts FROM posts GROUP BY day_utc ORDER BY day_utc;
-- Q03: hashtags de vocabulário controlado.
SELECT tag, COUNT(*) AS posts FROM posts LATERAL VIEW explode(split(hashtags,',')) t AS tag WHERE tag <> '' GROUP BY tag ORDER BY posts DESC,tag;
-- Q04: cobertura geográfica lexical, não presença física.
SELECT scope, COUNT(*) AS posts FROM posts GROUP BY scope ORDER BY posts DESC, scope;
-- Q05: menções comerciais por dia; não mede demanda.
SELECT day_utc, COUNT(*) AS posts FROM posts WHERE array_contains(split(themes,','),'vestuario_acessorios') GROUP BY day_utc ORDER BY day_utc;
-- Q06 opcional: curtidas médias com denominador explícito; nulos excluídos.
SELECT theme, COUNT(likes) AS n_com_curtidas, AVG(likes) AS media_curtidas FROM posts LATERAL VIEW explode(split(themes,',')) t AS theme GROUP BY theme ORDER BY theme;
