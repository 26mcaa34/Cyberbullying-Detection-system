# AI Cyberbullying Detection System
**Advanced Database Management System (ADBMS) Academic Project**  
*Master of Computer Applications (MCA)*

---

## 1. Project Overview

The **AI Cyberbullying Detection System** is an end-to-end database-driven web application designed to automatically detect and flag harmful, abusive, threatening, and bullying language in online messages or comments. 

Built specifically for an **MCA ADBMS academic project**, it demonstrates:
- A normalized 4-table MySQL relational schema adhering to 3rd Normal Form (3NF).
- Referential integrity using **Primary Keys**, **Foreign Keys**, and `ON DELETE CASCADE`.
- Atomic database transactions using `COMMIT` and `ROLLBACK` for multi-table updates.
- Parameterized SQL queries to eliminate SQL injection vulnerabilities.
- Cryptographic password hashing using `Werkzeug` (`scrypt`).
- A transparent Natural Language Processing (NLP) text classification engine combining **TF-IDF + Logistic Regression** and rule-based lexicon pattern matching.
- An interactive, responsive web frontend developed with HTML5, CSS3, and JavaScript.

---

## 2. Technologies Used

| Layer | Technology | Purpose |
|---|---|---|
| **Frontend** | HTML5, CSS3, JavaScript | Responsive user interface, sample prompt chips, confidence score meters |
| **Backend** | Python 3.10+, Flask 3.1+ | REST routing, session management, transaction orchestration |
| **Database** | MySQL Server 8.0 | Relational storage for users, messages, results, and reports |
| **Database Connector** | PyMySQL & Cryptography | Secure connection handling with parameterized queries |
| **AI / NLP** | Scikit-Learn (TF-IDF + Logistic Regression) | Text normalization, n-gram vectorization, and probabilistic classification |
| **DB Client** | MySQL Workbench 8.0 | Query execution, schema visualization, and faculty demonstration |
| **IDE** | Visual Studio Code | Application code editing and terminal management |

---

## 3. Relational Database Design

The database is named `cyberbullying_detection` and contains four interrelated tables:

### Table 1: `users`
*Stores registered user accounts and system administrators.*
* `user_id` (`INT`, `AUTO_INCREMENT`, **PRIMARY KEY**)
* `username` (`VARCHAR(50)`, `UNIQUE`, `NOT NULL`)
* `email` (`VARCHAR(100)`, `UNIQUE`, `NOT NULL`)
* `password_hash` (`VARCHAR(255)`, `NOT NULL`) &mdash; Salted cryptographic hash
* `role` (`ENUM('user', 'admin')`, `DEFAULT 'user'`)
* `created_at` (`TIMESTAMP`, `DEFAULT CURRENT_TIMESTAMP`)

### Table 2: `messages`
*Stores user-submitted comments or social messages for classification.*
* `message_id` (`INT`, `AUTO_INCREMENT`, **PRIMARY KEY**)
* `user_id` (`INT`, `NOT NULL`, **FOREIGN KEY** referencing `users.user_id` with `ON DELETE CASCADE`)
* `message_text` (`TEXT`, `NOT NULL`)
* `submitted_at` (`TIMESTAMP`, `DEFAULT CURRENT_TIMESTAMP`)

### Table 3: `detection_results`
*Stores AI predictions and explanations generated for each message.*
* `result_id` (`INT`, `AUTO_INCREMENT`, **PRIMARY KEY**)
* `message_id` (`INT`, `NOT NULL`, `UNIQUE`, **FOREIGN KEY** referencing `messages.message_id` with `ON DELETE CASCADE`)
* `predicted_category` (`VARCHAR(50)`, `NOT NULL`) &mdash; `'Cyberbullying'` or `'Non-Cyberbullying'`
* `confidence_score` (`DECIMAL(5, 2)`, `NOT NULL`) &mdash; Percentage score (e.g., 95.00%)
* `explanation` (`TEXT`, `NOT NULL`) &mdash; Breakdown of triggered categories and phrases
* `detected_at` (`TIMESTAMP`, `DEFAULT CURRENT_TIMESTAMP`)

### Table 4: `reports`
*Allows registered users to report/dispute detection results for administrative review.*
* `report_id` (`INT`, `AUTO_INCREMENT`, **PRIMARY KEY**)
* `result_id` (`INT`, `NOT NULL`, **FOREIGN KEY** referencing `detection_results.result_id` with `ON DELETE CASCADE`)
* `reported_by` (`INT`, `NOT NULL`, **FOREIGN KEY** referencing `users.user_id` with `ON DELETE CASCADE`)
* `reason` (`TEXT`, `NOT NULL`) &mdash; User's feedback/dispute reason
* `report_status` (`ENUM('Pending', 'Reviewed', 'Dismissed', 'Action Taken')`, `DEFAULT 'Pending'`)
* `reported_at` (`TIMESTAMP`, `DEFAULT CURRENT_TIMESTAMP`)

### Table 5: `complaints`
*Stores formal cyber crime & cyberbullying complaints filed by citizens/users with evidence and AI threat scores.*
* `complaint_id` (`INT`, `AUTO_INCREMENT`, **PRIMARY KEY**)
* `tracking_id` (`VARCHAR(30)`, `UNIQUE`, `NOT NULL`) &mdash; e.g. `CYBER-2026-84920`
* `user_id` (`INT`, `NULL`, **FOREIGN KEY** referencing `users.user_id` with `ON DELETE SET NULL`)
* `complainant_name` (`VARCHAR(100)`, `NOT NULL`)
* `contact_info` (`VARCHAR(150)`, `NOT NULL`)
* `complaint_type` (`VARCHAR(60)`, `NOT NULL`) &mdash; Ransomware, Cyberbullying, Harassment, etc.
* `incident_date` (`DATE`, `NOT NULL`), `incident_time` (`TIME`, `NOT NULL`)
* `police_station` (`VARCHAR(150)`, `NOT NULL`), `incident_location` (`VARCHAR(255)`, `NOT NULL`)
* `description` (`TEXT`, `NOT NULL`)
* `evidence_file` (`VARCHAR(255)`, `NULL`) &mdash; Screenshots, logs, or PDFs
* `detected_category` (`VARCHAR(50)`), `confidence_score` (`DECIMAL(5, 2)`)
* `cyberbullying_words` (`TEXT`), `normal_words` (`TEXT`)
* `status` (`ENUM('Pending Review', 'Under Investigation', 'Escalated to Cyber Cell', 'Resolved')`)
* `created_at` (`TIMESTAMP`, `DEFAULT CURRENT_TIMESTAMP`)

### Table 6: `social_monitored_comments`
*Stores social media comments scanned across Twitter/X, Instagram, YouTube, and Reddit.*
* `comment_id` (`INT`, `AUTO_INCREMENT`, **PRIMARY KEY**)
* `platform` (`VARCHAR(50)`, `NOT NULL`) &mdash; Twitter, Instagram, YouTube, Reddit
* `author_handle` (`VARCHAR(100)`, `NOT NULL`)
* `comment_text` (`TEXT`, `NOT NULL`)
* `is_bullying` (`BOOLEAN`, `DEFAULT 0`)
* `confidence_score` (`DECIMAL(5, 2)`)
* `flagged_words` (`TEXT`), `sentiment` (`VARCHAR(30)`)
* `action_taken` (`VARCHAR(50)`, `DEFAULT 'Flagged'`)
* `scanned_at` (`TIMESTAMP`, `DEFAULT CURRENT_TIMESTAMP`)

---

## 4. Entity Relationships & Referential Integrity

```
  +------------------+
  |      users       |
  +------------------+
  | PK: user_id      |
  |     username     |
  |     email        |
  |     role         |
  +--------+---------+
           | 1
           |
           | N
  +--------v---------+          1:1          +-------------------+
  |     messages     +-----------------------> detection_results |
  +------------------+                       +-------------------+
  | PK: message_id   |                       | PK: result_id     |
  | FK: user_id      |                       | FK: message_id    |
  |     message_text |                       |     predicted_cat |
  |     submitted_at |                       |     confidence    |
  +------------------+                       +---------+---------+
           |                                           | 1
           |                                           |
           | 1:N (reporter)                            | 1:N
           +-------------------\   /-------------------+
                                \ /
                          +------v------+
                          |   reports   |
                          +-------------+
                          | PK: report_id
                          | FK: result_id
                          | FK: reported_by
                          |     reason  |
                          |     status  |
                          +-------------+
```

### Key Relational Features for ADBMS:
1. **1-to-Many (`users` &rarr; `messages`)**: A registered user can analyze multiple messages over time.
2. **1-to-1 (`messages` &rarr; `detection_results`)**: Enforced by the `UNIQUE` constraint on `detection_results.message_id`. Each message has exactly one verified detection result.
3. **1-to-Many (`detection_results` &rarr; `reports`)**: A detection result can be contested by multiple users or reviewed repeatedly.
4. **Referential Integrity (`ON DELETE CASCADE`)**: When a test message is deleted, MySQL automatically purges the corresponding detection result and any associated reports, preventing orphan records.

---

## 5. Instructions to Run in Visual Studio Code

### Step 1: Open the Project in VS Code
1. Launch **Visual Studio Code**.
2. Go to **File &rarr; Open Folder...** and select `C:\ADBMS`.

### Step 2: Configure Environment Variables
Verify or edit the `.env` file in the project root:
```env
DB_HOST=localhost
DB_PORT=3306
DB_USER=root
DB_PASSWORD=Naveetha@2110
DB_NAME=cyberbullying_detection
SECRET_KEY=adbms_cyberbullying_detection_secret_key_2026
```

### Step 3: Install Required Python Packages
Open the integrated terminal in VS Code (`Ctrl + ` `) and run:
```bash
pip install -r requirements.txt
```

### Step 4: Initialize the MySQL Database
Execute the database initialization script (this sets up tables and default seed accounts):
```bash
python init_db.py
```

### Step 5: Start the Flask Application
Run the application:
```bash
python app.py
```
Open your web browser and navigate to:
```
http://127.0.0.1:5000
```

---

## 6. MySQL Workbench Setup & Verification

1. Open **MySQL Workbench**.
2. Connect to your local MySQL instance (`Local instance MySQL80`).
3. In the Navigator tab under **Schemas**, refresh to see `cyberbullying_detection`.
4. Open the file `database.sql` inside Workbench: **File &rarr; Open SQL Script... &rarr; `C:\ADBMS\database.sql`**.
5. Click the lightning bolt icon (⚡) to execute queries.

---

## 7. Important SQL Queries for Project Demonstration

Execute and explain these queries in MySQL Workbench during your faculty viva:

### Query 1: Display All Registered Users (Excluding Passwords)
```sql
USE cyberbullying_detection;

SELECT user_id, username, email, role, created_at 
FROM users 
ORDER BY user_id ASC;
```
*Explanation: Shows registered accounts and verifies role-based access without compromising credential security.*

### Query 2: Three-Table Relational JOIN
```sql
SELECT 
    u.username,
    m.message_id,
    m.message_text,
    d.predicted_category,
    d.confidence_score,
    d.explanation,
    d.detected_at
FROM users u
INNER JOIN messages m ON u.user_id = m.user_id
INNER JOIN detection_results d ON m.message_id = d.message_id
ORDER BY d.detected_at DESC;
```
*Explanation: Demonstrates joining three relational tables across foreign keys to present a complete audit trail of user activities.*

### Query 3: Aggregate Classification Summary (GROUP BY)
```sql
SELECT 
    predicted_category,
    COUNT(*) AS total_messages,
    ROUND(AVG(confidence_score), 2) AS average_confidence
FROM detection_results
GROUP BY predicted_category;
```
*Explanation: Demonstrates aggregate functions (`COUNT`, `AVG`, `ROUND`) and grouping in relational algebra.*

### Query 4: Review Pending User Reports (Four-Table JOIN)
```sql
SELECT 
    r.report_id,
    reporter.username AS reported_by,
    m.message_text,
    d.predicted_category,
    r.reason,
    r.report_status,
    r.reported_at
FROM reports r
INNER JOIN users reporter ON r.reported_by = reporter.user_id
INNER JOIN detection_results d ON r.result_id = d.result_id
INNER JOIN messages m ON d.message_id = m.message_id
WHERE r.report_status = 'Pending'
ORDER BY r.reported_at ASC;
```
*Explanation: Combines reports, users, results, and messages with a WHERE condition to filter pending review items.*

### Query 5: Demonstrate Referential Integrity (ON DELETE CASCADE)
```sql
-- Step A: Observe record in messages and detection_results
SELECT * FROM messages WHERE message_id = 5;
SELECT * FROM detection_results WHERE message_id = 5;

-- Step B: Delete parent message
DELETE FROM messages WHERE message_id = 5;

-- Step C: Notice that the child record in detection_results was automatically purged!
SELECT * FROM detection_results WHERE message_id = 5;
```

---

## 8. Test Accounts & Pre-Loaded Credentials

| Account Role | Username | Password | Purpose |
|---|---|---|---|
| **Administrator** | `admin` | `Admin@123` | Moderate reports, view system metrics, delete records |
| **Student / User** | `student1` | `Student@123` | Submit messages, view personal history, dispute results |
| **Student / User** | `naveetha` | `Student@123` | Test secondary submissions and reports |

*(Quick-fill buttons are also available on the `/login` webpage for 1-click viva testing).*

---

## 9. Academic Prototype Disclaimer & Limitations

1. **Academic Scope**: This system is designed as an educational ADBMS demonstration prototype.
2. **Detection Nuances**: The NLP model uses TF-IDF and n-gram classification along with a lexicon analyzer. It cannot always accurately capture subtle sarcasm, colloquial regional slang, or contextual irony.
3. **Human Moderation**: All automated flags should be corroborated by human review before taking moderation action.
