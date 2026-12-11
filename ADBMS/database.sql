-- ====================================================================
-- ADVANCED DATABASE MANAGEMENT SYSTEM (ADBMS) PROJECT
-- Project Title: AI Cyberbullying Detection
-- Database: cyberbullying_detection
-- Author: MCA Student Project
-- Tested on: MySQL 8.0 & MySQL Workbench
-- ====================================================================

-- --------------------------------------------------------------------
-- STEP 1: CREATE AND SELECT DATABASE
-- --------------------------------------------------------------------
CREATE DATABASE IF NOT EXISTS cyberbullying_detection;
USE cyberbullying_detection;

-- --------------------------------------------------------------------
-- STEP 2: DROP TABLES IN SAFE DEPENDENCY ORDER (CHILD FIRST, PARENT LAST)
-- --------------------------------------------------------------------
DROP TABLE IF EXISTS reports;
DROP TABLE IF EXISTS detection_results;
DROP TABLE IF EXISTS messages;
DROP TABLE IF EXISTS users;

-- --------------------------------------------------------------------
-- STEP 3: CREATE TABLE 1 - users
-- Purpose: Store registered users and administrator accounts.
-- Keys & Constraints:
--   - user_id: Primary Key, Auto Increment
--   - username: Unique, Not Null (prevents duplicate handles)
--   - email: Unique, Not Null (used for communication/identification)
--   - password_hash: Not Null (stores salted cryptographic hash)
--   - role: ENUM ('user', 'admin'), Default 'user'
-- --------------------------------------------------------------------
CREATE TABLE users (
    user_id INT AUTO_INCREMENT PRIMARY KEY,
    username VARCHAR(50) NOT NULL UNIQUE,
    email VARCHAR(100) NOT NULL UNIQUE,
    password_hash VARCHAR(255) NOT NULL,
    role ENUM('user', 'admin') NOT NULL DEFAULT 'user',
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- --------------------------------------------------------------------
-- STEP 4: CREATE TABLE 2 - messages
-- Purpose: Store messages submitted by users for cyberbullying analysis.
-- Keys & Constraints:
--   - message_id: Primary Key, Auto Increment
--   - user_id: Foreign Key referencing users(user_id) ON DELETE CASCADE
--   - message_text: Text content of the comment/message (Not Null)
--   - submitted_at: Timestamp of submission
-- --------------------------------------------------------------------
CREATE TABLE messages (
    message_id INT AUTO_INCREMENT PRIMARY KEY,
    user_id INT NOT NULL,
    message_text TEXT NOT NULL,
    submitted_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    CONSTRAINT fk_messages_users 
        FOREIGN KEY (user_id) 
        REFERENCES users(user_id) 
        ON DELETE CASCADE
        ON UPDATE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- --------------------------------------------------------------------
-- STEP 5: CREATE TABLE 3 - detection_results
-- Purpose: Store AI / rule-based classification results for each message.
-- Keys & Constraints:
--   - result_id: Primary Key, Auto Increment
--   - message_id: Foreign Key referencing messages(message_id) ON DELETE CASCADE (Unique 1-to-1)
--   - predicted_category: 'Cyberbullying' or 'Non-Cyberbullying'
--   - confidence_score: Decimal percentage (e.g. 95.50%)
--   - explanation: Diagnostic details explaining why it was flagged/cleared
--   - detected_at: Timestamp of classification
-- --------------------------------------------------------------------
CREATE TABLE detection_results (
    result_id INT AUTO_INCREMENT PRIMARY KEY,
    message_id INT NOT NULL UNIQUE,
    predicted_category VARCHAR(50) NOT NULL,
    confidence_score DECIMAL(5, 2) NOT NULL,
    explanation TEXT NOT NULL,
    detected_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    CONSTRAINT fk_results_messages 
        FOREIGN KEY (message_id) 
        REFERENCES messages(message_id) 
        ON DELETE CASCADE
        ON UPDATE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- --------------------------------------------------------------------
-- STEP 6: CREATE TABLE 4 - reports
-- Purpose: Allow users to report detection results for administrative review.
-- Keys & Constraints:
--   - report_id: Primary Key, Auto Increment
--   - result_id: Foreign Key referencing detection_results(result_id) ON DELETE CASCADE
--   - reported_by: Foreign Key referencing users(user_id) ON DELETE CASCADE
--   - reason: Text rationale provided by the reporting user
--   - report_status: ENUM ('Pending', 'Reviewed', 'Dismissed', 'Action Taken')
--   - reported_at: Timestamp of report creation
-- --------------------------------------------------------------------
CREATE TABLE reports (
    report_id INT AUTO_INCREMENT PRIMARY KEY,
    result_id INT NOT NULL,
    reported_by INT NOT NULL,
    reason TEXT NOT NULL,
    report_status ENUM('Pending', 'Reviewed', 'Dismissed', 'Action Taken') NOT NULL DEFAULT 'Pending',
    reported_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    CONSTRAINT fk_reports_results 
        FOREIGN KEY (result_id) 
        REFERENCES detection_results(result_id) 
        ON DELETE CASCADE
        ON UPDATE CASCADE,
    CONSTRAINT fk_reports_users 
        FOREIGN KEY (reported_by) 
        REFERENCES users(user_id) 
        ON DELETE CASCADE
        ON UPDATE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- --------------------------------------------------------------------
-- STEP 7: CREATE TABLE 5 - complaints
-- Purpose: Store formal cyber crime & cyberbullying complaints filed by citizens/users.
-- --------------------------------------------------------------------
CREATE TABLE IF NOT EXISTS complaints (
    complaint_id INT AUTO_INCREMENT PRIMARY KEY,
    tracking_id VARCHAR(30) NOT NULL UNIQUE,
    user_id INT NULL,
    complainant_name VARCHAR(100) NOT NULL,
    contact_info VARCHAR(150) NOT NULL,
    complaint_type VARCHAR(60) NOT NULL,
    incident_date VARCHAR(50) NOT NULL,
    incident_time VARCHAR(50) NOT NULL,
    police_station VARCHAR(150) NOT NULL,
    incident_location VARCHAR(255) NOT NULL,
    description TEXT NOT NULL,
    evidence_file VARCHAR(255) NULL,
    detected_category VARCHAR(50) DEFAULT 'Non-Cyberbullying',
    confidence_score DECIMAL(5, 2) DEFAULT 0.00,
    cyberbullying_words TEXT NULL,
    normal_words TEXT NULL,
    status ENUM('Pending Review', 'Under Investigation', 'Escalated to Cyber Cell', 'Resolved') DEFAULT 'Pending Review',
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    CONSTRAINT fk_complaints_users 
        FOREIGN KEY (user_id) 
        REFERENCES users(user_id) 
        ON DELETE SET NULL
        ON UPDATE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- --------------------------------------------------------------------
-- STEP 8: CREATE TABLE 6 - social_monitored_comments
-- Purpose: Store social media comments scanned for toxic/cyberbullying words.
-- --------------------------------------------------------------------
CREATE TABLE IF NOT EXISTS social_monitored_comments (
    comment_id INT AUTO_INCREMENT PRIMARY KEY,
    platform VARCHAR(50) NOT NULL,
    post_url VARCHAR(255) NULL,
    author_handle VARCHAR(100) NOT NULL,
    comment_text TEXT NOT NULL,
    is_bullying BOOLEAN NOT NULL DEFAULT 0,
    confidence_score DECIMAL(5, 2) NOT NULL DEFAULT 0.00,
    flagged_words TEXT NULL,
    sentiment VARCHAR(30) DEFAULT 'Neutral',
    action_taken VARCHAR(50) DEFAULT 'Flagged',
    scanned_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- --------------------------------------------------------------------
-- STEP 9: SAMPLE SEED DATA
-- Default Passwords:
--   - admin / Admin@123
--   - student1 / Student@123
--   - naveetha / Student@123
-- --------------------------------------------------------------------
INSERT INTO users (username, email, password_hash, role) VALUES
('admin', 'admin@cyberbullying.edu', 'scrypt:32768:8:1$f8hg6IZMmmq63ynt$d60b8609a7b09e5da5a3bca883bc84b8c0ec757e7a9c66cd52acb9369c379d0c9b3e0c0e83c229a0ae4f75e094ea6861ef98c00c646870b8c8af141bd93ee0e9', 'admin'),
('student1', 'student1@cyberbullying.edu', 'scrypt:32768:8:1$PhZZ6R5mV3u44tzw$b0d1dcf94ce49c131de5e0ab2241dc7937867c4979e003bfe485d72d84b368abec8cc3693180fc286a087d76289d188fed390f8de94e7b95f2f63fd9150c0701', 'user'),
('naveetha', 'naveetha@cyberbullying.edu', 'scrypt:32768:8:1$PhZZ6R5mV3u44tzw$b0d1dcf94ce49c131de5e0ab2241dc7937867c4979e003bfe485d72d84b368abec8cc3693180fc286a087d76289d188fed390f8de94e7b95f2f63fd9150c0701', 'user');

-- Sample Messages
INSERT INTO messages (user_id, message_text, submitted_at) VALUES
(2, 'Great work on the database presentation today! You explained normalization very clearly.', NOW() - INTERVAL 2 HOUR),
(2, 'You are such a stupid idiot and nobody wants you in this college project.', NOW() - INTERVAL 1 HOUR),
(3, 'Can you please share the lab manual for Advanced DBMS?', NOW() - INTERVAL 45 MINUTE),
(3, 'Shut up you worthless loser, get lost and never come back.', NOW() - INTERVAL 30 MINUTE),
(2, 'I will beat you up after class you moron.', NOW() - INTERVAL 15 MINUTE);

-- Sample Detection Results
INSERT INTO detection_results (message_id, predicted_category, confidence_score, explanation, detected_at) VALUES
(1, 'Non-Cyberbullying', 62.45, 'The message is classified as Non-Cyberbullying with 62.45% confidence. No threatening terms, abusive words, or toxic harassment patterns were detected.', NOW() - INTERVAL 2 HOUR),
(2, 'Cyberbullying', 88.50, 'The text has been flagged as potential Cyberbullying with 88.5% confidence. Identified harmful language categories: Insult / Abusive Language. Triggered keywords/phrases: \'stupid\', \'idiot\'.', NOW() - INTERVAL 1 HOUR),
(3, 'Non-Cyberbullying', 64.78, 'The message is classified as Non-Cyberbullying with 64.78% confidence. Academic and polite inquiry.', NOW() - INTERVAL 45 MINUTE),
(4, 'Cyberbullying', 87.20, 'The text has been flagged as potential Cyberbullying with 87.2% confidence. Identified harmful language categories: Insult / Abusive Language, Harassment / Exclusion. Triggered keywords/phrases: \'worthless\', \'loser\', \'get lost\'.', NOW() - INTERVAL 30 MINUTE),
(5, 'Cyberbullying', 95.00, 'The text has been flagged as potential Cyberbullying with 95.0% confidence. Identified harmful language categories: Threat / Intimidation, Insult / Abusive Language. Triggered keywords/phrases: \'i will beat\', \'moron\'.', NOW() - INTERVAL 15 MINUTE);

-- Sample Report (User reports message 4 for administrative verification)
INSERT INTO reports (result_id, reported_by, reason, report_status, reported_at) VALUES
(2, 2, 'I want to dispute this flag; it was sarcastic banter between friends.', 'Pending', NOW() - INTERVAL 20 MINUTE),
(4, 3, 'Severe harassment targeting a student, requesting immediate moderator action.', 'Reviewed', NOW() - INTERVAL 10 MINUTE);

-- ====================================================================
-- DEMONSTRATION & VIVA SQL QUERIES (FOR MYSQL WORKBENCH)
-- ====================================================================

-- 1. Display all registered users (Excluding password hash for security)
SELECT user_id, username, email, role, created_at 
FROM users 
ORDER BY user_id ASC;

-- 2. Display all submitted messages with author details (INNER JOIN)
SELECT 
    m.message_id,
    u.username,
    u.role,
    m.message_text,
    m.submitted_at
FROM messages m
INNER JOIN users u ON m.user_id = u.user_id
ORDER BY m.submitted_at DESC;

-- 3. Display detection results with classification and confidence
SELECT 
    result_id,
    message_id,
    predicted_category,
    confidence_score,
    explanation,
    detected_at
FROM detection_results
ORDER BY detected_at DESC;

-- 4. Three-Table Relational JOIN: Users + Messages + Detection Results
-- Demonstrates foreign key navigation across 3 relational entities.
    
-- 5. Count total analyzed messages (Aggregate function)
SELECT COUNT(*) AS total_messages_analyzed 
FROM messages;

-- 6. Count messages grouped by predicted category (Aggregation with GROUP BY)
SELECT 
    predicted_category,
    COUNT(*) AS count_per_category,
    ROUND(AVG(confidence_score), 2) AS average_confidence_percentage
FROM detection_results
GROUP BY predicted_category;

-- 7. Display all pending reports awaiting administrative review (JOIN with filters)
SELECT 
    r.report_id,
    r.result_id,
    u.username AS reported_by_user,
    m.message_text,
    d.predicted_category,
    r.reason,
    r.report_status,
    r.reported_at
FROM reports r
INNER JOIN users u ON r.reported_by = u.user_id
INNER JOIN detection_results d ON r.result_id = d.result_id
INNER JOIN messages m ON d.message_id = m.message_id
WHERE r.report_status = 'Pending'
ORDER BY r.reported_at ASC;

-- 8. UPDATE Query: Admin updates the status of a report
UPDATE reports
SET report_status = 'Action Taken'
WHERE report_id = 1;

-- 9. DELETE Query Demonstration with Referential Integrity (ON DELETE CASCADE)
-- Deleting a test message will automatically remove its associated detection_result and report!
-- (Uncomment to demonstrate CASCADE delete in MySQL Workbench)
-- DELETE FROM messages WHERE message_id = 5;
