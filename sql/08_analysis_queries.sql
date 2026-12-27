USE project10;

-- Q3: Dubai median price per sqm, saal-wise aur Off-Plan/Ready alag, YoY ke saath
WITH ranked AS (
  SELECT sale_year, reg_type, price_per_sqm,
         ROW_NUMBER() OVER (PARTITION BY sale_year, reg_type ORDER BY price_per_sqm) AS rn,
         COUNT(*)     OVER (PARTITION BY sale_year, reg_type) AS cnt
  FROM dubai_clean
  WHERE is_core_psf = 1
),
med AS (
  SELECT sale_year, reg_type, MAX(cnt) AS txns,
         ROUND(AVG(CASE WHEN rn IN (FLOOR((cnt+1)/2), CEIL((cnt+1)/2)) THEN price_per_sqm END)) AS median_psm
  FROM ranked
  GROUP BY sale_year, reg_type
)
SELECT sale_year, reg_type, txns, median_psm,
       ROUND((median_psm / LAG(median_psm) OVER (PARTITION BY reg_type ORDER BY sale_year) - 1) * 100, 2) AS yoy_pct
FROM med
ORDER BY reg_type, sale_year;

-- Q3b: Dubai median price per sqm, dono type milake, price index 2019 = 100 ke saath
WITH ranked AS (
  SELECT sale_year, price_per_sqm,
         ROW_NUMBER() OVER (PARTITION BY sale_year ORDER BY price_per_sqm) AS rn,
         COUNT(*)     OVER (PARTITION BY sale_year) AS cnt
  FROM dubai_clean
  WHERE is_core_psf = 1
),
med AS (
  SELECT sale_year, MAX(cnt) AS txns,
         ROUND(AVG(CASE WHEN rn IN (FLOOR((cnt+1)/2), CEIL((cnt+1)/2)) THEN price_per_sqm END)) AS median_psm
  FROM ranked
  GROUP BY sale_year
)
SELECT sale_year, txns, median_psm,
       ROUND((median_psm / LAG(median_psm) OVER (ORDER BY sale_year) - 1) * 100, 2) AS yoy_pct,
       ROUND(median_psm / FIRST_VALUE(median_psm) OVER (ORDER BY sale_year) * 100, 1) AS index_2019
FROM med
ORDER BY sale_year;

-- Q4: Monthly transactions (London + Dubai), MoM % aur rolling 3-month average, sirf 2025 dikhao
SELECT *
FROM (
  SELECT city, month_start, txns,
         LAG(txns) OVER (PARTITION BY city ORDER BY month_start) AS prev_txns,
         ROUND((txns / LAG(txns) OVER (PARTITION BY city ORDER BY month_start) - 1) * 100, 1) AS mom_pct,
         ROUND(AVG(txns) OVER (PARTITION BY city ORDER BY month_start
                               ROWS BETWEEN 2 PRECEDING AND CURRENT ROW), 0) AS roll3_avg
  FROM (
    SELECT 'London' AS city, DATE_FORMAT(sale_date, '%Y-%m-01') AS month_start, COUNT(*) AS txns
    FROM uk_clean
    GROUP BY DATE_FORMAT(sale_date, '%Y-%m-01')
    UNION ALL
    SELECT 'Dubai', DATE_FORMAT(sale_date, '%Y-%m-01'), COUNT(*)
    FROM dubai_clean
    GROUP BY DATE_FORMAT(sale_date, '%Y-%m-01')
  ) monthly
) q
WHERE month_start >= '2025-01-01'
ORDER BY city, month_start;

-- Q5a: Dubai ke top 10 areas, 2025 median price per sqm (kam se kam 200 sales wale)
WITH ranked AS (
  SELECT area_name, price_per_sqm,
         ROW_NUMBER() OVER (PARTITION BY area_name ORDER BY price_per_sqm) AS rn,
         COUNT(*)     OVER (PARTITION BY area_name) AS cnt
  FROM dubai_clean
  WHERE is_core_psf = 1 AND sale_year = 2025
),
area_med AS (
  SELECT area_name, MAX(cnt) AS txns,
         ROUND(AVG(CASE WHEN rn IN (FLOOR((cnt+1)/2), CEIL((cnt+1)/2)) THEN price_per_sqm END)) AS median_psm
  FROM ranked
  GROUP BY area_name
  HAVING MAX(cnt) >= 200
)
SELECT RANK() OVER (ORDER BY median_psm DESC) AS price_rank, area_name, txns, median_psm
FROM area_med
ORDER BY price_rank
LIMIT 10;

-- Q5b: London ke top 10 boroughs, 2025 median price (kam se kam 200 sales wale)
WITH ranked AS (
  SELECT district, price,
         ROW_NUMBER() OVER (PARTITION BY district ORDER BY price) AS rn,
         COUNT(*)     OVER (PARTITION BY district) AS cnt
  FROM uk_clean
  WHERE is_core = 1 AND sale_year = 2025
),
borough_med AS (
  SELECT district, MAX(cnt) AS txns,
         ROUND(AVG(CASE WHEN rn IN (FLOOR((cnt+1)/2), CEIL((cnt+1)/2)) THEN price END)) AS median_price
  FROM ranked
  GROUP BY district
  HAVING MAX(cnt) >= 200
)
SELECT RANK() OVER (ORDER BY median_price DESC) AS price_rank, district, txns, median_price
FROM borough_med
ORDER BY price_rank
LIMIT 10;

-- Q6a: Dubai 2025, price per sqm ko 5 barabar bands me baanto (NTILE), har band me off-plan %
WITH banded AS (
  SELECT price_per_sqm, reg_type,
         NTILE(5) OVER (ORDER BY price_per_sqm) AS band
  FROM dubai_clean
  WHERE is_core_psf = 1 AND sale_year = 2025
)
SELECT band, COUNT(*) AS txns,
       ROUND(MIN(price_per_sqm)) AS min_psm,
       ROUND(MAX(price_per_sqm)) AS max_psm,
       ROUND(100 * SUM(reg_type = 'Off-Plan') / COUNT(*), 1) AS offplan_pct
FROM banded
GROUP BY band
ORDER BY band;

-- Q6b: London 2025, price ke 5 bands, har band me new-build %
WITH banded AS (
  SELECT price, is_new,
         NTILE(5) OVER (ORDER BY price) AS band
  FROM uk_clean
  WHERE is_core = 1 AND sale_year = 2025
)
SELECT band, COUNT(*) AS txns,
       MIN(price) AS min_price,
       MAX(price) AS max_price,
       ROUND(100 * SUM(is_new) / COUNT(*), 1) AS newbuild_pct
FROM banded
GROUP BY band
ORDER BY band;

-- Q7: JOIN, property type ka lookup table banake London 2025 median price by type
CREATE TABLE IF NOT EXISTS uk_property_type (
  code CHAR(1) PRIMARY KEY,
  type_name VARCHAR(30) NOT NULL
);
INSERT IGNORE INTO uk_property_type VALUES
  ('D', 'Detached'), ('S', 'Semi-detached'), ('T', 'Terraced'), ('F', 'Flat'), ('O', 'Other');

WITH ranked AS (
  SELECT t.type_name, u.price,
         ROW_NUMBER() OVER (PARTITION BY t.type_name ORDER BY u.price) AS rn,
         COUNT(*)     OVER (PARTITION BY t.type_name) AS cnt
  FROM uk_clean u
  JOIN uk_property_type t ON t.code = u.property_type
  WHERE u.is_core = 1 AND u.sale_year = 2025
)
SELECT type_name, MAX(cnt) AS txns,
       ROUND(AVG(CASE WHEN rn IN (FLOOR((cnt+1)/2), CEIL((cnt+1)/2)) THEN price END)) AS median_price
FROM ranked
GROUP BY type_name
ORDER BY median_price DESC;