USE project10;

WITH ranked AS (
  SELECT sale_year,
         price,
         ROW_NUMBER() OVER (PARTITION BY sale_year ORDER BY price) AS rn,
         COUNT(*)     OVER (PARTITION BY sale_year)              AS cnt
  FROM uk_clean
  WHERE is_core = 1
),
yearly AS (
  SELECT sale_year,
         ROUND(AVG(CASE
           WHEN rn IN (FLOOR((cnt + 1) / 2), CEIL((cnt + 1) / 2)) THEN price
         END)) AS median_price
  FROM ranked
  GROUP BY sale_year
)
SELECT sale_year,
       median_price,
       LAG(median_price) OVER (ORDER BY sale_year) AS prev_median,
       ROUND((median_price / LAG(median_price) OVER (ORDER BY sale_year) - 1) * 100, 2) AS yoy_pct
FROM yearly
ORDER BY sale_year;