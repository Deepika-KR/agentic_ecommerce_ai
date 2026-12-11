CREATE DATABASE IF NOT EXISTS ecommerce_db;
USE ecommerce_db;

CREATE TABLE IF NOT EXISTS ecommerce (
    id INT AUTO_INCREMENT PRIMARY KEY,
    record_type ENUM('product', 'order') NOT NULL,
    customer_name VARCHAR(120) NULL,
    product_name VARCHAR(160) NOT NULL,
    quantity INT NOT NULL DEFAULT 1,
    unit_price DECIMAL(10,2) NOT NULL DEFAULT 0.00,
    status ENUM('available', 'placed', 'cancelled') NOT NULL DEFAULT 'available',
    created_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP
);

-- Seed products only when the table has no product records.
INSERT INTO ecommerce (record_type, product_name, quantity, unit_price, status)
SELECT 'product', 'Wireless Mouse', 50, 799.00, 'available'
WHERE NOT EXISTS (
    SELECT 1 FROM ecommerce WHERE record_type = 'product' AND product_name = 'Wireless Mouse'
);
INSERT INTO ecommerce (record_type, product_name, quantity, unit_price, status)
SELECT 'product', 'Mechanical Keyboard', 25, 2499.00, 'available'
WHERE NOT EXISTS (
    SELECT 1 FROM ecommerce WHERE record_type = 'product' AND product_name = 'Mechanical Keyboard'
);
INSERT INTO ecommerce (record_type, product_name, quantity, unit_price, status)
SELECT 'product', 'USB-C Hub', 30, 1599.00, 'available'
WHERE NOT EXISTS (
    SELECT 1 FROM ecommerce WHERE record_type = 'product' AND product_name = 'USB-C Hub'
);
INSERT INTO ecommerce (record_type, product_name, quantity, unit_price, status)
SELECT 'product', 'Laptop Stand', 20, 1199.00, 'available'
WHERE NOT EXISTS (
    SELECT 1 FROM ecommerce WHERE record_type = 'product' AND product_name = 'Laptop Stand'
);

-- A sample order record for demonstration. It is inserted only once.
INSERT INTO ecommerce
    (record_type, customer_name, product_name, quantity, unit_price, status)
SELECT 'order', 'Demo Customer', 'Wireless Mouse', 1, 799.00, 'placed'
WHERE NOT EXISTS (
    SELECT 1 FROM ecommerce
    WHERE record_type = 'order'
      AND customer_name = 'Demo Customer'
      AND product_name = 'Wireless Mouse'
);
