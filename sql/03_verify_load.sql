USE project10;

SELECT 'uk' AS tbl, COUNT(*) AS row_count FROM stg_uk_london
UNION ALL
SELECT 'dubai', COUNT(*) FROM stg_dubai_sales;

SELECT record_status, LENGTH(record_status) AS len, COUNT(*) AS n
FROM stg_uk_london GROUP BY record_status, LENGTH(record_status);

SELECT quality_flags, LENGTH(quality_flags) AS len, COUNT(*) AS n
FROM stg_dubai_sales GROUP BY quality_flags, LENGTH(quality_flags) ORDER BY n DESC;

SELECT * FROM stg_uk_london LIMIT 3;
SELECT * FROM stg_dubai_sales LIMIT 3;