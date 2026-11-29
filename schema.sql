-- MySQL schema for the BookNest AWS bookstore starter.
CREATE DATABASE IF NOT EXISTS bookstore_db CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
USE bookstore_db;

CREATE TABLE IF NOT EXISTS books (
  id BIGINT UNSIGNED NOT NULL AUTO_INCREMENT PRIMARY KEY,
  title VARCHAR(255) NOT NULL,
  author VARCHAR(255) NOT NULL,
  category VARCHAR(80) NOT NULL,
  description TEXT,
  price DECIMAL(10,2) NOT NULL,
  stock_quantity INT NOT NULL DEFAULT 0,
  is_active BOOLEAN NOT NULL DEFAULT TRUE,
  created_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
  updated_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  INDEX idx_books_category (category),
  INDEX idx_books_active (is_active)
);
CREATE TABLE IF NOT EXISTS customers (
  id BIGINT UNSIGNED NOT NULL AUTO_INCREMENT PRIMARY KEY,
  full_name VARCHAR(200) NOT NULL,
  email VARCHAR(254) NOT NULL UNIQUE,
  created_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP
);
CREATE TABLE IF NOT EXISTS orders (
  id BIGINT UNSIGNED NOT NULL AUTO_INCREMENT PRIMARY KEY,
  customer_id BIGINT UNSIGNED NULL,
  order_status ENUM('PENDING','CONFIRMED','CANCELLED','FULFILLED') NOT NULL DEFAULT 'PENDING',
  subtotal DECIMAL(10,2) NOT NULL,
  currency CHAR(3) NOT NULL DEFAULT 'INR',
  created_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
  CONSTRAINT fk_orders_customer FOREIGN KEY (customer_id) REFERENCES customers(id)
);
CREATE TABLE IF NOT EXISTS order_items (
  id BIGINT UNSIGNED NOT NULL AUTO_INCREMENT PRIMARY KEY,
  order_id BIGINT UNSIGNED NOT NULL,
  book_id BIGINT UNSIGNED NOT NULL,
  quantity INT UNSIGNED NOT NULL,
  unit_price DECIMAL(10,2) NOT NULL,
  CONSTRAINT fk_items_order FOREIGN KEY (order_id) REFERENCES orders(id),
  CONSTRAINT fk_items_book FOREIGN KEY (book_id) REFERENCES books(id)
);

INSERT INTO books (title, author, category, description, price, stock_quantity) VALUES
('The Quiet Forest','Mira Bennett','Fiction','A gentle story about finding home in unexpected places.',399.00,20),
('Build Tomorrow','Arjun Mehta','Technology','A practical guide to thinking clearly about technology and the future.',549.00,15),
('The Art of Enough','Nora Williams','Self-help','Small, thoughtful habits for a more intentional life.',329.00,25),
('Numbers That Matter','Dev Shah','Business','Make better decisions by asking better questions of data.',499.00,12),
('A Universe Within','Dr. Leena Rao','Science','Big scientific ideas told through the everyday world around us.',629.00,10),
('Letters to the Sea','Ivy Clarke','Fiction','A coastal mystery about memory, family, and second chances.',359.00,18),
('Small Systems, Big Impact','Kavya Iyer','Technology','How reliable systems are designed, tested, and improved.',599.00,14),
('Start With Why Not','Rohan Kapoor','Business','A fresh approach to creativity, experimentation, and work.',449.00,11);
