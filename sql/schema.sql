-- ============================================================
-- Crime Management System - Database Schema
-- Database: cms_db
-- ============================================================

CREATE DATABASE IF NOT EXISTS cms_db;
USE cms_db;

-- ============================================================
-- USERS TABLE
-- ============================================================
CREATE TABLE IF NOT EXISTS users (
    user_id       INT AUTO_INCREMENT PRIMARY KEY,
    name          VARCHAR(100)  NOT NULL,
    address       VARCHAR(200)  NOT NULL,
    dob           DATE          NOT NULL,
    age           INT           NOT NULL,
    aadhaar       VARCHAR(12)   NOT NULL,
    pan           VARCHAR(10)   NOT NULL,
    email         VARCHAR(100)  NOT NULL UNIQUE,
    password_hash VARCHAR(255)  NOT NULL,
    created_at    TIMESTAMP     DEFAULT CURRENT_TIMESTAMP
);

-- ============================================================
-- OFFICERS TABLE
-- ============================================================
CREATE TABLE IF NOT EXISTS officers (
    officer_id    INT AUTO_INCREMENT PRIMARY KEY,
    name          VARCHAR(100)  NOT NULL,
    rank_name     VARCHAR(50)   NOT NULL,
    username      VARCHAR(50)   NOT NULL UNIQUE,
    password_hash VARCHAR(255)  NOT NULL,
    active_cases  INT           DEFAULT 0,
    created_at    TIMESTAMP     DEFAULT CURRENT_TIMESTAMP
);

-- ============================================================
-- STATION HEAD TABLE
-- ============================================================
CREATE TABLE IF NOT EXISTS station_head (
    head_id       INT AUTO_INCREMENT PRIMARY KEY,
    username      VARCHAR(50)   NOT NULL UNIQUE,
    password_hash VARCHAR(255)  NOT NULL
);

-- ============================================================
-- INCIDENTS TABLE
-- ============================================================
CREATE TABLE IF NOT EXISTS incidents (
    incident_id   INT AUTO_INCREMENT PRIMARY KEY,
    title         VARCHAR(100)  NOT NULL,
    description   TEXT          NOT NULL,
    incident_type VARCHAR(50)   NOT NULL,
    status        VARCHAR(20)   NOT NULL DEFAULT 'INITIATED',
    reported_date DATETIME      NOT NULL DEFAULT CURRENT_TIMESTAMP,
    user_id       INT           NOT NULL,
    officer_id    INT           NULL,
    CONSTRAINT fk_incidents_user    FOREIGN KEY (user_id)    REFERENCES users(user_id)    ON DELETE CASCADE,
    CONSTRAINT fk_incidents_officer FOREIGN KEY (officer_id) REFERENCES officers(officer_id) ON DELETE SET NULL
);

-- ============================================================
-- DEFAULT STATION HEAD (password = admin123 bcrypt hash)
-- NOTE: The application inserts this via Python/bcrypt on first run.
--       Run the app once; it will detect the empty table and seed it.
-- ============================================================
