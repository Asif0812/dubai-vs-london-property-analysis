USE project10;

WITH ranked AS (
  SELECT sale_year,
         price,
         ROW_NUMBER() OVER (PARTITION BY sale_year ORDER BY price) AS rn,
         COUNT(*)     OVER (PARTITION BY sale_year)              AS cnt
  FROM uk_clean
  WHERE is_core = 1
)
SELECT sale_year,
       COUNT(*)          AS txns,
       ROUND(AVG(price)) AS avg_price,
       ROUND(AVG(CASE
         WHEN rn IN (FLOOR((cnt + 1) / 2), CEIL((cnt + 1) / 2)) THEN price
       END)) AS median_price
FROM ranked
GROUP BY sale_year
ORDER BY sale_year;