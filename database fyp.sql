CREATE DATABASE halalinsight_db;

USE halalinsight_db;

-- table for users data
CREATE TABLE users (
    user_id INT AUTO_INCREMENT PRIMARY KEY,
    name VARCHAR(100),
    email VARCHAR(100) UNIQUE,
    password VARCHAR(255),
    role ENUM('Distributor','Staff','Admin')
);

-- table for products
CREATE TABLE products(
    product_id INT AUTO_INCREMENT PRIMARY KEY,
    distributor_id INT,
    product_name VARCHAR(200),
    category VARCHAR(100),
    image_path TEXT,
    ingredient_text TEXT,
    overall_status ENUM('Halal','Non-Halal','Doubtful'),
    submission_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY(distributor_id)
    REFERENCES users(user_id)
);

-- table for ingredients
CREATE TABLE ingredient_results(
    ingredient_id INT AUTO_INCREMENT PRIMARY KEY,
    product_id INT,
    ingredient_name TEXT,
    predicted_status ENUM('Halal','Non-Halal','Doubtful'),
    confidence_score DECIMAL(5,2),
    FOREIGN KEY(product_id)
    REFERENCES products(product_id)
);

-- table for staff verification (doubtful)
CREATE TABLE staff_verification(
    verification_id INT AUTO_INCREMENT PRIMARY KEY,
    product_id INT,
    staff_id INT,
    verification_result ENUM('Approved','Rejected'),
    remarks TEXT,
    verified_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    
    FOREIGN KEY(product_id)
    REFERENCES products(product_id),

    FOREIGN KEY(staff_id)
    REFERENCES users(user_id)
);

-- table for market analysis
CREATE TABLE market_analysis(
    analysis_id INT AUTO_INCREMENT PRIMARY KEY,
    product_id INT,
    average_price DECIMAL(8,2),
    average_rating DECIMAL(5,2),
    trend_score DECIMAL(5,2),
    sentiment_score DECIMAL(5,2),
    demand_score DECIMAL(5,2),
    competition_score DECIMAL(5,2),
    marketability_score DECIMAL(5,2),
    marketability_status VARCHAR(100),

    FOREIGN KEY(product_id)
    REFERENCES products(product_id)
);

-- table for ai recommendation
CREATE TABLE recommendations (
    recommendation_id INT AUTO_INCREMENT PRIMARY KEY,
    product_id INT,
    recommendation_text TEXT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (product_id) REFERENCES products(product_id)
);
-- dummy testing
INSERT INTO users(name,email,password,role)
VALUES
('Alya',
'alya@gmail.com',
'123',
'Distributor');

INSERT INTO users(name,email,password,role)
VALUES
('Amirul',
'amirul@gmail.com',
'123',
'Staff');

SELECT * FROM products;
SELECT * FROM ingredient_results;
SELECT * FROM market_analysis;
SELECT * FROM recommendations;
SELECT * FROM staff_verification;

SET SQL_SAFE_UPDATES = 0;
DELETE FROM staff_verification;
DELETE FROM ingredient_results;
DELETE FROM market_analysis;
DELETE FROM recommendations;
DELETE FROM products;
select * from users;
ALTER TABLE products AUTO_INCREMENT = 1;
ALTER TABLE ingredient_results AUTO_INCREMENT = 1;
ALTER TABLE market_analysis AUTO_INCREMENT = 1;
ALTER TABLE recommendations AUTO_INCREMENT = 1;
ALTER TABLE staff_verification AUTO_INCREMENT = 1;


