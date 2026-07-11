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
    verified_date TIMESTAMP,
    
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
    average_rating DECIMAL(3,2),
    sentiment VARCHAR(50),
    market_score DECIMAL(5,2),
    recommendation TEXT,

    FOREIGN KEY(product_id)
    REFERENCES products(product_id)
);

-- dummy testing
INSERT INTO users(name,email,password,role)
VALUES
('Alya',
'alya@gmail.com',
'123',
'Distributor');
SELECT * FROM users;