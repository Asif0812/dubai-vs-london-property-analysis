CREATE DATABASE IF NOT EXISTS project10 CHARACTER SET utf8mb4;
USE project10;

DROP TABLE IF EXISTS stg_uk_london;
CREATE TABLE stg_uk_london (
  transaction_id VARCHAR(255),
  price VARCHAR(255),
  date_of_transfer VARCHAR(255),
  postcode VARCHAR(255),
  property_type VARCHAR(255),
  old_new VARCHAR(255),
  duration VARCHAR(255),
  paon VARCHAR(255),
  saon VARCHAR(255),
  street VARCHAR(255),
  locality VARCHAR(255),
  town_city VARCHAR(255),
  district VARCHAR(255),
  county VARCHAR(255),
  ppd_category VARCHAR(255),
  record_status VARCHAR(255)
);

DROP TABLE IF EXISTS stg_dubai_sales;
CREATE TABLE stg_dubai_sales (
  transaction_id VARCHAR(255),
  instance_date VARCHAR(255),
  reg_type_label VARCHAR(255),
  area_id VARCHAR(255),
  area_name_en VARCHAR(255),
  project_name VARCHAR(255),
  master_project_name VARCHAR(255),
  building_name VARCHAR(255),
  property_type_label VARCHAR(255),
  property_sub_type VARCHAR(255),
  usage_label VARCHAR(255),
  rooms_bucket VARCHAR(255),
  has_parking VARCHAR(255),
  area_sqm VARCHAR(255),
  price_aed VARCHAR(255),
  price_psf VARCHAR(255),
  procedure_id VARCHAR(255),
  procedure_name_en VARCHAR(255),
  is_pre_registration VARCHAR(255),
  quality_flags VARCHAR(255)
);