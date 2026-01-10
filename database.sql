-- Create Database
CREATE DATABASE IF NOT EXISTS pujaseva_db
    DEFAULT CHARACTER SET utf8mb4
    DEFAULT COLLATE utf8mb4_unicode_ci;
USE pujaseva_db;

-- Users Table
CREATE TABLE users (
    id CHAR(36) PRIMARY KEY,
    email VARCHAR(255) UNIQUE NOT NULL,
    phone VARCHAR(20) UNIQUE NOT NULL,
    first_name VARCHAR(50) NOT NULL,
    last_name VARCHAR(50) NOT NULL,
    user_type ENUM('customer', 'pandit', 'admin') DEFAULT 'customer',
    
    address TEXT,
    city VARCHAR(100),
    state VARCHAR(100),
    pincode VARCHAR(10),
    country VARCHAR(100) DEFAULT 'India',
    
    profile_picture VARCHAR(255),
    date_of_birth DATE,
    is_verified BOOLEAN DEFAULT FALSE,
    verification_documents VARCHAR(255),
    
    is_active BOOLEAN DEFAULT TRUE,
    is_staff BOOLEAN DEFAULT FALSE,
    is_superuser BOOLEAN DEFAULT FALSE,
    
    date_joined DATETIME NOT NULL,
    last_login DATETIME,
    updated_at DATETIME NOT NULL,
    
    otp VARCHAR(6),
    otp_created_at DATETIME,
    
    password VARCHAR(128) NOT NULL,
    
    INDEX idx_email (email),
    INDEX idx_phone (phone),
    INDEX idx_user_type (user_type),
    INDEX idx_is_active (is_active)
);

-- Puja Categories Table
CREATE TABLE puja_categories (
    id CHAR(36) PRIMARY KEY,
    name VARCHAR(100) UNIQUE NOT NULL,
    slug VARCHAR(100) UNIQUE NOT NULL,
    description TEXT,
    icon VARCHAR(50),
    is_active BOOLEAN DEFAULT TRUE,
    display_order INT DEFAULT 0,
    created_at DATETIME NOT NULL,
    updated_at DATETIME NOT NULL
);

-- Pujas Table
CREATE TABLE pujas (
    id CHAR(36) PRIMARY KEY,
    name VARCHAR(200) NOT NULL,
    slug VARCHAR(200) UNIQUE NOT NULL,
    short_description VARCHAR(300),
    detailed_description TEXT NOT NULL,
    
    base_price DECIMAL(10,2) NOT NULL CHECK (base_price >= 0),
    discounted_price DECIMAL(10,2) CHECK (discounted_price >= 0),
    
    category_id CHAR(36),
    duration ENUM('1-2', '2-3', '3-4', '4-5', 'full_day', 'multiple_days') DEFAULT '2-3',
    samagri_required TEXT,
    samagri_provided TEXT,
    benefits TEXT,
    instructions TEXT,
    
    main_image VARCHAR(255),
    gallery_images JSON DEFAULT (JSON_ARRAY()),
    
    is_featured BOOLEAN DEFAULT FALSE,
    is_active BOOLEAN DEFAULT TRUE,
    display_order INT DEFAULT 0,
    
    created_at DATETIME NOT NULL,
    updated_at DATETIME NOT NULL,
    created_by_id CHAR(36),
    
    FOREIGN KEY (category_id) REFERENCES puja_categories(id) ON DELETE SET NULL,
    FOREIGN KEY (created_by_id) REFERENCES users(id) ON DELETE SET NULL,
    
    INDEX idx_slug (slug),
    INDEX idx_category (category_id),
    INDEX idx_is_active (is_active),
    INDEX idx_is_featured (is_featured)
);

-- Pandits Table
CREATE TABLE pandits (
    id CHAR(36) PRIMARY KEY,
    user_id CHAR(36) UNIQUE NOT NULL,
    
    gender ENUM('male', 'female', 'other') DEFAULT 'male',
    date_of_birth DATE,
    experience_years INT DEFAULT 0,
    qualification VARCHAR(255),
    specialization TEXT,
    languages JSON DEFAULT (JSON_ARRAY()),
    additional_skills TEXT,
    
    hourly_rate DECIMAL(10,2) DEFAULT 0,
    is_available BOOLEAN DEFAULT TRUE,
    is_verified BOOLEAN DEFAULT FALSE,
    rating DECIMAL(3,2) DEFAULT 0,
    total_bookings INT DEFAULT 0,
    
    id_proof VARCHAR(255),
    photo VARCHAR(255),
    certificates JSON DEFAULT (JSON_ARRAY()),
    
    max_bookings_per_day INT DEFAULT 2,
    created_at DATETIME NOT NULL,
    updated_at DATETIME NOT NULL,
    
    FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE
);

-- Bookings Table
CREATE TABLE bookings (
    id CHAR(36) PRIMARY KEY,
    booking_id VARCHAR(20) UNIQUE NOT NULL,
    
    user_id CHAR(36) NOT NULL,
    puja_id CHAR(36) NOT NULL,
    pandit_id CHAR(36),
    address_id CHAR(36),
    
    booking_date DATETIME NOT NULL,
    puja_date DATE NOT NULL,
    puja_time TIME NOT NULL,
    duration_hours DECIMAL(4,1) DEFAULT 2.0,
    
    full_address TEXT NOT NULL,
    landmark VARCHAR(255),
    city VARCHAR(100) NOT NULL,
    state VARCHAR(100) NOT NULL,
    pincode VARCHAR(10) NOT NULL,
    
    special_instructions TEXT,
    number_of_people INT DEFAULT 1,
    samagri_provided BOOLEAN DEFAULT TRUE,
    
    base_amount DECIMAL(10,2) NOT NULL,
    discount_amount DECIMAL(10,2) DEFAULT 0,
    tax_amount DECIMAL(10,2) DEFAULT 0,
    total_amount DECIMAL(10,2) NOT NULL,
    advance_paid DECIMAL(10,2) DEFAULT 0,
    
    status ENUM('pending', 'confirmed', 'assigned', 'in_progress', 'completed', 'cancelled', 'refunded') DEFAULT 'pending',
    payment_status ENUM('pending', 'paid', 'failed', 'refunded', 'partially_refunded') DEFAULT 'pending',
    cancellation_reason TEXT,
    
    payment_id CHAR(36),
    
    created_at DATETIME NOT NULL,
    updated_at DATETIME NOT NULL,
    confirmed_at DATETIME,
    completed_at DATETIME,
    cancelled_at DATETIME,
    
    FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE,
    FOREIGN KEY (puja_id) REFERENCES pujas(id) ON DELETE CASCADE,
    FOREIGN KEY (pandit_id) REFERENCES pandits(id) ON DELETE SET NULL,
    FOREIGN KEY (address_id) REFERENCES user_addresses(id) ON DELETE SET NULL,
    FOREIGN KEY (payment_id) REFERENCES payments(id) ON DELETE SET NULL,
    
    INDEX idx_booking_id (booking_id),
    INDEX idx_user_status (user_id, status),
    INDEX idx_puja_date_status (puja_date, status),
    INDEX idx_status_payment (status, payment_status)
);

-- Payments Table
CREATE TABLE payments (
    id CHAR(36) PRIMARY KEY,
    payment_id VARCHAR(100) UNIQUE NOT NULL,
    order_id VARCHAR(100),
    
    user_id CHAR(36) NOT NULL,
    booking_id CHAR(36),
    
    amount DECIMAL(10,2) NOT NULL,
    currency CHAR(3) DEFAULT 'INR',
    payment_method ENUM('razorpay', 'paytm', 'cash', 'card', 'bank_transfer') NOT NULL,
    gateway VARCHAR(20) DEFAULT 'razorpay',
    status ENUM('created', 'authorized', 'captured', 'refunded', 'failed') DEFAULT 'created',
    
    gateway_payment_id VARCHAR(100),
    gateway_order_id VARCHAR(100),
    gateway_signature TEXT,
    
    description TEXT,
    receipt VARCHAR(100),
    notes JSON DEFAULT (JSON_OBJECT()),
    
    created_at DATETIME NOT NULL,
    updated_at DATETIME NOT NULL,
    captured_at DATETIME,
    
    FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE,
    FOREIGN KEY (booking_id) REFERENCES bookings(id) ON DELETE SET NULL,
    
    INDEX idx_payment_id (payment_id),
    INDEX idx_user_status (user_id, status),
    INDEX idx_booking (booking_id)
);

-- Donations Table
CREATE TABLE donations (
    id CHAR(36) PRIMARY KEY,
    donation_id VARCHAR(20) UNIQUE NOT NULL,
    
    donor_name VARCHAR(255) NOT NULL,
    donor_email VARCHAR(255),
    donor_phone VARCHAR(20),
    donor_address TEXT,
    
    amount DECIMAL(10,2) NOT NULL CHECK (amount > 0),
    purpose ENUM('temple_maintenance', 'education', 'food_distribution', 'medical', 'other') DEFAULT 'other',
    message TEXT,
    is_anonymous BOOLEAN DEFAULT FALSE,
    
    payment_status ENUM('pending', 'paid', 'failed') DEFAULT 'pending',
    payment_id CHAR(36),
    receipt_number VARCHAR(50),
    
    created_at DATETIME NOT NULL,
    updated_at DATETIME NOT NULL,
    
    FOREIGN KEY (payment_id) REFERENCES payments(id) ON DELETE SET NULL,
    
    INDEX idx_donation_id (donation_id),
    INDEX idx_donor_email (donor_email)
);

-- Insert Sample Data

-- Sample Puja Categories
INSERT INTO puja_categories (id, name, slug, description, icon, display_order) VALUES
(UUID(), 'Daily Puja', 'daily-puja', 'Daily worship rituals', 'home', 1),
(UUID(), 'Festival Puja', 'festival-puja', 'Special pujas for festivals', 'festival', 2),
(UUID(), 'Vedic Puja', 'vedic-puja', 'Traditional Vedic rituals', 'book', 3),
(UUID(), 'Havan/Homa', 'havan-homa', 'Fire rituals', 'fire', 4),
(UUID(), 'Special Occasion', 'special-occasion', 'Pujas for special occasions', 'gift', 5);

-- Sample Pujas
INSERT INTO pujas (id, name, slug, short_description, detailed_description, base_price, category_id) VALUES
(UUID(), 'Satyanarayan Puja', 'satyanarayan-puja', 'For prosperity and happiness', 'Detailed description...', 2500, (SELECT id FROM puja_categories WHERE slug='daily-puja')),
(UUID(), 'Ganesh Puja', 'ganesh-puja', 'For success and removing obstacles', 'Detailed description...', 1800, (SELECT id FROM puja_categories WHERE slug='daily-puja')),
(UUID(), 'Maha Mrityunjay Jaap', 'maha-mrityunjay-jaap', 'For health and longevity', 'Detailed description...', 5000, (SELECT id FROM puja_categories WHERE slug='vedic-puja'));

-- Sample Admin User
INSERT INTO users (id, email, phone, first_name, last_name, user_type, is_verified, is_staff, is_superuser, password, date_joined) VALUES
(UUID(), 'admin@pujaseva.com', '+919876543210', 'Admin', 'User', 'admin', TRUE, TRUE, TRUE, 'pbkdf2_sha256$600000$abc123...', NOW());

-- Create Stored Procedures

-- Procedure to get booking statistics
DELIMITER //
CREATE PROCEDURE GetBookingStatistics(IN start_date DATE, IN end_date DATE)
BEGIN
    SELECT 
        COUNT(*) as total_bookings,
        SUM(total_amount) as total_revenue,
        AVG(total_amount) as avg_booking_value,
        COUNT(DISTINCT user_id) as unique_customers
    FROM bookings
    WHERE puja_date BETWEEN start_date AND end_date
    AND status != 'cancelled';
END //
DELIMITER ;

-- Procedure to get pandit performance
DELIMITER //
CREATE PROCEDURE GetPanditPerformance(IN pandit_id CHAR(36))
BEGIN
    SELECT 
        p.user_id,
        u.first_name,
        u.last_name,
        COUNT(b.id) as total_bookings,
        SUM(b.total_amount) as total_revenue,
        AVG(bf.pandit_rating) as avg_rating
    FROM pandits p
    JOIN users u ON p.user_id = u.id
    LEFT JOIN bookings b ON p.id = b.pandit_id
    LEFT JOIN booking_feedbacks bf ON b.id = bf.booking_id
    WHERE p.id = pandit_id
    GROUP BY p.id, u.first_name, u.last_name;
END //
DELIMITER ;

-- Create Views

-- View for active bookings
CREATE VIEW active_bookings_view AS
SELECT 
    b.*,
    u.email as user_email,
    p.name as puja_name,
    pd.user_id as pandit_user_id
FROM bookings b
JOIN users u ON b.user_id = u.id
JOIN pujas p ON b.puja_id = p.id
LEFT JOIN pandits pd ON b.pandit_id = pd.id
WHERE b.status IN ('confirmed', 'assigned', 'in_progress')
AND b.puja_date >= CURDATE();

-- View for revenue report
CREATE VIEW daily_revenue_view AS
SELECT 
    DATE(p.created_at) as date,
    COUNT(p.id) as total_payments,
    SUM(p.amount) as total_amount,
    COUNT(DISTINCT p.user_id) as unique_payers
FROM payments p
WHERE p.status = 'captured'
GROUP BY DATE(p.created_at);