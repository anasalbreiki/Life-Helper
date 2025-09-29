CREATE DATABASE IF NOT EXISTS lifehelper;
USE lifehelper;

-- This table stores all registered users (customers and service providers)
CREATE TABLE user(
    id INT AUTO_INCREMENT PRIMARY KEY,
    username VARCHAR(50) NOT NULL,
    password_hash VARCHAR(255) NOT NULL,
    role ENUM('customer','provider') NOT NULL,
    phone_number VARCHAR(20) NOT NULL UNIQUE,
    email VARCHAR(100) NOT NULL UNIQUE,
    bio TEXT,
    location VARCHAR(100),
    profile_image VARCHAR(255),
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);


-- Services posted by providers, may require advance payment
CREATE TABLE service(
    id INT AUTO_INCREMENT PRIMARY KEY,
    provider_id INT NOT NULL,
    title VARCHAR(100) NOT NULL,
    description TEXT,
    category VARCHAR(100),
    price DECIMAL(10, 3) NOT NULL,
    location VARCHAR(100),
    requires_advance_payment BOOLEAN DEFAULT FALSE,
    advance_percentage INT DEFAULT NULL, -- percentage of the total price required in advance
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    is_active BOOLEAN DEFAULT TRUE,

    FOREIGN KEY (provider_id) REFERENCES user(id)
);


CREATE TABLE service_image(
    id INT AUTO_INCREMENT PRIMARY KEY,
    service_id INT NOT NULL,
    image_path VARCHAR(255) NOT NULL, -- store the path to the image file IF ADDED

    FOREIGN KEY (service_id) REFERENCES service(id)
);


-- Bookings made by customers for services
CREATE TABLE booking(
    id INT AUTO_INCREMENT PRIMARY KEY,
    help_id INT NOT NULL,
    customer_id INT NOT NULL,
    status ENUM('pending','confirmed','done','canceled') DEFAULT 'pending',
    notes TEXT,
    booking_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP,

    FOREIGN KEY (help_id) REFERENCES service(id),
    FOREIGN KEY (customer_id) REFERENCES user(id)
);


-- Payment records for bookings (can be multiple per booking)
CREATE TABLE payment(
    id INT AUTO_INCREMENT PRIMARY KEY,
    booking_id INT NOT NULL,
    amount_paid DECIMAL(10, 3) NOT NULL,
    payment_method ENUM('cash','credit_card', 'paypal', 'bank_transfer') DEFAULT 'cash',
    payment_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP,

    FOREIGN KEY (booking_id) REFERENCES booking(id)
);


-- Reviews submitted by customers after payment
CREATE TABLE review(
    id INT AUTO_INCREMENT PRIMARY KEY,
    payment_id INT NOT NULL,
    rating INT CHECK (rating >= 1 AND rating <= 10),
    comment TEXT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,

    FOREIGN KEY (payment_id) REFERENCES payment(id)
);





-- change the user table to make email unique and nullable
ALTER TABLE user MODIFY email VARCHAR(100) NULL UNIQUE;




