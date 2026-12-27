USE project10;

-- ============ UK London clean ============
DROP TABLE IF EXISTS uk_clean;
CREATE TABLE uk_clean (
  transaction_id  VARCHAR(40)   NOT NULL PRIMARY KEY,
  price           INT UNSIGNED  NOT NULL,
  sale_date       DATE          NOT NULL,
  sale_year       SMALLINT      NOT NULL,
  sale_month      TINYINT       NOT NULL,
  postcode        VARCHAR(10)   NULL,
  district        VARCHAR(60)   NOT NULL,
  property_type   CHAR(1)       NOT NULL,
  is_new          TINYINT       NOT NULL,
  tenure          CHAR(1)       NOT NULL,
  ppd_category    CHAR(1)       NOT NULL,
  flag_price_low  TINYINT       NOT NULL,
  flag_cat_b      TINYINT       NOT NULL,
  flag_type_o     TINYINT       NOT NULL,
  flag_price_high TINYINT       NOT NULL,
  is_core         TINYINT       NOT NULL,
  KEY idx_year (sale_year),
  KEY idx_core (is_core, sale_year)
);

INSERT INTO uk_clean
SELECT transaction_id, price, sale_date, YEAR(sale_date), MONTH(sale_date),
       postcode, district, property_type, is_new, tenure, ppd_category,
       price <= 10000,
       ppd_category = 'B',
       property_type = 'O',
       price >= 20000000,
       (price > 10000 AND ppd_category <> 'B' AND property_type <> 'O')
FROM (
  SELECT transaction_id,
         CAST(price AS UNSIGNED) AS price,
         STR_TO_DATE(LEFT(date_of_transfer, 10), '%Y-%m-%d') AS sale_date,
         NULLIF(postcode, '') AS postcode,
         district,
         property_type,
         (old_new = 'Y') AS is_new,
         duration AS tenure,
         ppd_category
  FROM stg_uk_london
) t;

-- ============ Dubai 2019-2025 clean ============
DROP TABLE IF EXISTS dubai_clean;
CREATE TABLE dubai_clean (
  transaction_id      VARCHAR(40)      NOT NULL PRIMARY KEY,
  sale_date           DATE             NOT NULL,
  sale_year           SMALLINT         NOT NULL,
  sale_month          TINYINT          NOT NULL,
  reg_type            VARCHAR(10)      NOT NULL,
  area_id             INT UNSIGNED     NOT NULL,
  area_name           VARCHAR(255)     NOT NULL,
  project_name        VARCHAR(255)     NULL,
  property_type_label VARCHAR(30)      NOT NULL,
  property_sub_type   VARCHAR(60)      NULL,
  usage_label         VARCHAR(30)      NOT NULL,
  rooms_bucket        VARCHAR(30)      NULL,
  area_sqm            DECIMAL(14,2)    NOT NULL,
  price_aed           DECIMAL(15,2)    NOT NULL,
  quality_flags       TINYINT UNSIGNED NOT NULL,
  flag_price_floor    TINYINT          NOT NULL,
  flag_area_range     TINYINT          NOT NULL,
  flag_psf_outlier    TINYINT          NOT NULL,
  flag_not_home       TINYINT          NOT NULL,
  is_core_psf         TINYINT          NOT NULL,
  price_per_sqm       DECIMAL(12,2)    NULL,
  KEY idx_year (sale_year),
  KEY idx_core (is_core_psf, sale_year)
);

INSERT INTO dubai_clean
SELECT transaction_id, sale_date, YEAR(sale_date), MONTH(sale_date),
       reg_type, area_id, area_name, project_name, property_type_label,
       property_sub_type, usage_label, rooms_bucket, area_sqm, price_aed, qf,
       (qf & 1) > 0,
       (qf & 2) > 0,
       (qf & 4) > 0,
       NOT (usage_label = 'Residential' AND property_type_label IN ('Unit', 'Villa')),
       (qf = 0 AND usage_label = 'Residential' AND property_type_label IN ('Unit', 'Villa')),
       NULL
FROM (
  SELECT transaction_id,
         CAST(instance_date AS DATE) AS sale_date,
         reg_type_label AS reg_type,
         CAST(area_id AS UNSIGNED) AS area_id,
         area_name_en AS area_name,
         NULLIF(project_name, '') AS project_name,
         property_type_label,
         NULLIF(property_sub_type, '') AS property_sub_type,
         usage_label,
         NULLIF(rooms_bucket, '') AS rooms_bucket,
         CAST(area_sqm AS DECIMAL(14,2)) AS area_sqm,
         CAST(price_aed AS DECIMAL(15,2)) AS price_aed,
         CAST(quality_flags AS UNSIGNED) AS qf
  FROM stg_dubai_sales
  WHERE instance_date >= '2019-01-01' AND instance_date < '2026-01-01'
) t;

UPDATE dubai_clean
SET price_per_sqm = price_aed / area_sqm
WHERE is_core_psf = 1;