-- =========================
-- Veritabanı
-- =========================
CREATE DATABASE IF NOT EXISTS cdc_db;
USE cdc_db;

-- =========================
-- Ana Tablolar
-- =========================
CREATE TABLE IF NOT EXISTS Customers (
    customer_id INT AUTO_INCREMENT PRIMARY KEY,
    name VARCHAR(100),
    email VARCHAR(150)
);

CREATE TABLE IF NOT EXISTS Orders (
    order_id INT AUTO_INCREMENT PRIMARY KEY,
    customer_id INT,
    product VARCHAR(100),
    amount DECIMAL(10,2),
    status VARCHAR(50),
    FOREIGN KEY (customer_id) REFERENCES Customers(customer_id)
);

-- =========================
-- Log Tabloları
-- =========================
CREATE TABLE IF NOT EXISTS Orders_log (
    log_id INT AUTO_INCREMENT PRIMARY KEY,
    operation VARCHAR(10),
    table_name VARCHAR(50),
    order_id INT,
    customer_id INT,
    product VARCHAR(100),
    amount DECIMAL(10,2),
    status VARCHAR(50),
    changed_at DATETIME DEFAULT CURRENT_TIMESTAMP,
    transferred TINYINT DEFAULT 0
);

CREATE TABLE IF NOT EXISTS Customers_log (
    log_id INT AUTO_INCREMENT PRIMARY KEY,
    operation VARCHAR(10),
    table_name VARCHAR(50),
    customer_id INT,
    name VARCHAR(100),
    email VARCHAR(150),
    changed_at DATETIME DEFAULT CURRENT_TIMESTAMP,
    transferred TINYINT DEFAULT 0
);

-- =========================
-- Trigger'lar - Orders
-- =========================
DELIMITER //

CREATE TRIGGER orders_after_insert
AFTER INSERT ON Orders
FOR EACH ROW
BEGIN
    INSERT INTO Orders_log (operation, table_name, order_id, customer_id, product, amount, status)
    VALUES ('INSERT', 'Orders', NEW.order_id, NEW.customer_id, NEW.product, NEW.amount, NEW.status);
END //

CREATE TRIGGER orders_after_update
AFTER UPDATE ON Orders
FOR EACH ROW
BEGIN
    INSERT INTO Orders_log (operation, table_name, order_id, customer_id, product, amount, status)
    VALUES ('UPDATE', 'Orders', NEW.order_id, NEW.customer_id, NEW.product, NEW.amount, NEW.status);
END //

CREATE TRIGGER orders_after_delete
AFTER DELETE ON Orders
FOR EACH ROW
BEGIN
    INSERT INTO Orders_log (operation, table_name, order_id, customer_id, product, amount, status)
    VALUES ('DELETE', 'Orders', OLD.order_id, OLD.customer_id, OLD.product, OLD.amount, OLD.status);
END //

-- =========================
-- Trigger'lar - Customers
-- =========================
CREATE TRIGGER customers_after_insert
AFTER INSERT ON Customers
FOR EACH ROW
BEGIN
    INSERT INTO Customers_log (operation, table_name, customer_id, name, email)
    VALUES ('INSERT', 'Customers', NEW.customer_id, NEW.name, NEW.email);
END //

CREATE TRIGGER customers_after_update
AFTER UPDATE ON Customers
FOR EACH ROW
BEGIN
    INSERT INTO Customers_log (operation, table_name, customer_id, name, email)
    VALUES ('UPDATE', 'Customers', NEW.customer_id, NEW.name, NEW.email);
END //

CREATE TRIGGER customers_after_delete
AFTER DELETE ON Customers
FOR EACH ROW
BEGIN
    INSERT INTO Customers_log (operation, table_name, customer_id, name, email)
    VALUES ('DELETE', 'Customers', OLD.customer_id, OLD.name, OLD.email);
END //

DELIMITER ;
