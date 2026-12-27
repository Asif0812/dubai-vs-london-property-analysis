USE project10;

SELECT COUNT(*) AS total_rows, SUM(flag_price_low) AS price_low, SUM(flag_cat_b) AS cat_b,
       SUM(flag_type_o) AS type_o, SUM(flag_price_high) AS price_high, SUM(is_core) AS core_rows
FROM uk_clean;

SELECT sale_year, COUNT(*) AS rows_per_year FROM uk_clean GROUP BY sale_year ORDER BY sale_year;

SELECT COUNT(*) AS total_rows, SUM(flag_price_floor) AS price_floor, SUM(flag_area_range) AS area_range,
       SUM(flag_psf_outlier) AS psf_outlier, SUM(quality_flags > 0) AS any_flag,
       SUM(flag_not_home) AS not_home, SUM(is_core_psf) AS core_rows,
       SUM(price_per_sqm IS NOT NULL) AS psm_filled
FROM dubai_clean;

SELECT sale_year, COUNT(*) AS rows_per_year FROM dubai_clean GROUP BY sale_year ORDER BY sale_year;