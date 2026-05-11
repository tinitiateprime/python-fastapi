-- FastAPI Tutorial 3 - Loan Management Database
-- Run: psql -U postgres -f postgresql_loan_management_db.sql

CREATE DATABASE loan_management;
\c loan_management

CREATE TABLE customers (
    customer_id SERIAL PRIMARY KEY,
    first_name  VARCHAR(50)  NOT NULL,
    last_name   VARCHAR(50)  NOT NULL,
    email       VARCHAR(100) UNIQUE NOT NULL,
    phone       VARCHAR(20),
    created_at  TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE loans (
    loan_id       SERIAL PRIMARY KEY,
    customer_id   INT REFERENCES customers(customer_id) ON DELETE CASCADE,
    loan_amount   NUMERIC(12, 2) NOT NULL,
    interest_rate NUMERIC(5, 2)  NOT NULL,
    term_months   INT            NOT NULL,
    status        VARCHAR(20)    DEFAULT 'pending',
    applied_at    TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE users (
    id              SERIAL PRIMARY KEY,
    username        VARCHAR(50)  UNIQUE NOT NULL,
    email           VARCHAR(100) UNIQUE NOT NULL,
    hashed_password VARCHAR(255) NOT NULL,
    is_active       BOOLEAN DEFAULT TRUE
);

-- Sample data
INSERT INTO customers (first_name, last_name, email, phone) VALUES
    ('Alice',   'Smith',   'alice@example.com',   '555-1001'),
    ('Bob',     'Johnson', 'bob@example.com',     '555-1002'),
    ('Charlie', 'Brown',   'charlie@example.com', '555-1003');

INSERT INTO loans (customer_id, loan_amount, interest_rate, term_months, status) VALUES
    (1, 15000.00, 5.50,  36, 'approved'),
    (1, 5000.00,  7.25,  12, 'pending'),
    (2, 25000.00, 4.75,  60, 'approved'),
    (3, 10000.00, 6.00,  24, 'rejected');
