SET GLOBAL local_infile = 1;
USE project10;

TRUNCATE TABLE stg_uk_london;
LOAD DATA LOCAL INFILE 'C:/Users/asif4/Downloads/project10_dubai_london/data/clean/uk_london_2019_2025.csv'
INTO TABLE stg_uk_london
CHARACTER SET utf8mb4
FIELDS TERMINATED BY ',' OPTIONALLY ENCLOSED BY '"' ESCAPED BY ''
LINES TERMINATED BY '\n'
IGNORE 1 LINES
(transaction_id, price, date_of_transfer, postcode, property_type, old_new, duration,
 paon, saon, street, locality, town_city, district, county, ppd_category, @rs)
SET record_status = TRIM(TRAILING '\r' FROM @rs);

TRUNCATE TABLE stg_dubai_sales;
LOAD DATA LOCAL INFILE 'C:/Users/asif4/Downloads/project10_dubai_london/data/raw/dubai/dubai_sales.csv'
INTO TABLE stg_dubai_sales
CHARACTER SET utf8mb4
FIELDS TERMINATED BY ',' OPTIONALLY ENCLOSED BY '"' ESCAPED BY ''
LINES TERMINATED BY '\n'
IGNORE 1 LINES
(transaction_id, instance_date, reg_type_label, area_id, area_name_en, project_name,
 master_project_name, building_name, property_type_label, property_sub_type, usage_label,
 rooms_bucket, has_parking, area_sqm, price_aed, price_psf, procedure_id,
 procedure_name_en, is_pre_registration, @qf)
SET quality_flags = TRIM(TRAILING '\r' FROM @qf);