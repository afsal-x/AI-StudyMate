-- AI StudyMate MySQL database setup
-- Run this file in MySQL Workbench or the MySQL command line.

CREATE DATABASE IF NOT EXISTS ai_studymate
  CHARACTER SET utf8mb4
  COLLATE utf8mb4_unicode_ci;

USE ai_studymate;

CREATE TABLE IF NOT EXISTS students (
    id INT AUTO_INCREMENT PRIMARY KEY,
    name VARCHAR(100) NOT NULL,
    email VARCHAR(150) NOT NULL UNIQUE,
    password_hash VARCHAR(255) NOT NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- The app.py file creates these tables automatically when the relevant
-- pages are used: subjects, study_plans, and study_tasks.
