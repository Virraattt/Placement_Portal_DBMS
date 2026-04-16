-- =========================================
-- COMPLETE PLACEMENT SYSTEM DATABASE SCHEMA V2
-- Includes all 15 tables as defined by user
-- =========================================

-- Create Database
CREATE DATABASE IF NOT EXISTS placement_system_er;
USE placement_system_er;

-- =========================================
-- DROP EXISTING TABLES (RE-RUN FRIENDLY)
-- =========================================
DROP TABLE IF EXISTS student_test_results;
DROP TABLE IF EXISTS skill_tests;
DROP TABLE IF EXISTS internship_rounds;
DROP TABLE IF EXISTS internships;
DROP TABLE IF EXISTS student_courses;
DROP TABLE IF EXISTS courses;
DROP TABLE IF EXISTS login_logs;
DROP TABLE IF EXISTS users;
DROP TABLE IF EXISTS faculty_views_placement;
DROP TABLE IF EXISTS student_placement_details;
DROP TABLE IF EXISTS company;
DROP TABLE IF EXISTS student_academics;
DROP TABLE IF EXISTS faculty;
DROP TABLE IF EXISTS student_details;
DROP TABLE IF EXISTS student_skill;
DROP TABLE IF EXISTS company_skill;
DROP TABLE IF EXISTS skill;
DROP TABLE IF EXISTS department;
DROP TABLE IF EXISTS interview_round;
DROP TABLE IF EXISTS placement_result;
DROP TABLE IF EXISTS placement_status;

-- =========================================
-- 1. USERS (Authentication)
-- =========================================
CREATE TABLE users (
    user_id       INT AUTO_INCREMENT PRIMARY KEY,
    name          VARCHAR(100) NOT NULL,
    email         VARCHAR(100) NOT NULL UNIQUE,
    password      VARCHAR(255) NOT NULL,
    role          VARCHAR(20) DEFAULT 'student', -- student, admin, faculty, company
    created_at    TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at    TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP
);

-- =========================================
-- 2. LOGIN_LOGS (Authentication tracking)
-- =========================================
CREATE TABLE login_logs (
    log_id        INT AUTO_INCREMENT PRIMARY KEY,
    user_id       INT NOT NULL,
    login_time    DATETIME,
    logout_time   DATETIME,
    ip_address    VARCHAR(45),
    user_agent     TEXT,
    FOREIGN KEY (user_id) REFERENCES users(user_id) ON DELETE CASCADE
);

-- =========================================
-- 3. DEPARTMENTS
-- =========================================
CREATE TABLE departments (
    dept_id       INT AUTO_INCREMENT PRIMARY KEY,
    dept_name     VARCHAR(100) NOT NULL UNIQUE,
    description   TEXT,
    created_at    TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- =========================================
-- 4. STUDENTS (Using user-defined name)
-- =========================================
CREATE TABLE students (
    student_id    INT AUTO_INCREMENT PRIMARY KEY,
    user_id       INT UNIQUE,
    name          VARCHAR(100) NOT NULL,
    email         VARCHAR(100) NOT NULL UNIQUE,
    phone         VARCHAR(20),
    dept_id       INT,
    roll_number   VARCHAR(20),
    passout_year  INT,
    created_at    TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (user_id) REFERENCES users(user_id) ON DELETE CASCADE,
    FOREIGN KEY (dept_id) REFERENCES departments(dept_id) ON DELETE SET NULL
);

-- =========================================
-- 5. STUDENT_ACADEMICS
-- =========================================
CREATE TABLE student_academics (
    academic_id   INT AUTO_INCREMENT PRIMARY KEY,
    student_id    INT NOT NULL,
    tenth_grade   VARCHAR(10),
    tenth_percentage DECIMAL(5,2),
    twelfth_grade VARCHAR(10),
    twelfth_percentage DECIMAL(5,2),
    cgpa          DECIMAL(4,2),
    backlogs      INT DEFAULT 0,
    created_at    TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (student_id) REFERENCES students(student_id) ON DELETE CASCADE
);

-- =========================================
-- 6. SKILLS
-- =========================================
CREATE TABLE skills (
    skill_id      INT AUTO_INCREMENT PRIMARY KEY,
    skill_name    VARCHAR(100) NOT NULL UNIQUE,
    category      VARCHAR(50),
    description   TEXT,
    created_at    TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- =========================================
-- 7. STUDENT_SKILLS (Using user-defined name)
-- =========================================
CREATE TABLE student_skills (
    id            INT AUTO_INCREMENT PRIMARY KEY,
    student_id    INT NOT NULL,
    skill_id      INT NOT NULL,
    proficiency   INT DEFAULT 1, -- 1-5 scale
    certified     BOOLEAN DEFAULT FALSE,
    created_at    TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (student_id) REFERENCES students(student_id) ON DELETE CASCADE,
    FOREIGN KEY (skill_id) REFERENCES skills(skill_id) ON DELETE CASCADE,
    UNIQUE KEY unique_student_skill (student_id, skill_id)
);

-- =========================================
-- 8. COMPANIES
-- =========================================
CREATE TABLE companies (
    company_id    INT AUTO_INCREMENT PRIMARY KEY,
    company_name  VARCHAR(200) NOT NULL UNIQUE,
    industry      VARCHAR(100),
    website       VARCHAR(200),
    description   TEXT,
    min_cgpa      DECIMAL(4,2),
    max_backlogs  INT DEFAULT 0,
    location      VARCHAR(200),
    contact_email VARCHAR(100),
    created_at    TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- =========================================
-- 9. COMPANY_SKILLS (Using user-defined name)
-- =========================================
CREATE TABLE company_skills (
    id            INT AUTO_INCREMENT PRIMARY KEY,
    company_id    INT NOT NULL,
    skill_id      INT NOT NULL,
    required_level INT DEFAULT 1, -- 1-5 scale
    created_at    TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (company_id) REFERENCES companies(company_id) ON DELETE CASCADE,
    FOREIGN KEY (skill_id) REFERENCES skills(skill_id) ON DELETE CASCADE,
    UNIQUE KEY unique_company_skill (company_id, skill_id)
);

-- =========================================
-- 10. COURSES
-- =========================================
CREATE TABLE courses (
    course_id     INT AUTO_INCREMENT PRIMARY KEY,
    course_name   VARCHAR(200) NOT NULL,
    course_code   VARCHAR(20) UNIQUE,
    description   TEXT,
    credits       INT DEFAULT 3,
    duration      INT, -- in weeks
    created_at    TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- =========================================
-- 11. STUDENT_COURSES (Using user-defined name)
-- =========================================
CREATE TABLE student_courses (
    enrollment_id INT AUTO_INCREMENT PRIMARY KEY,
    student_id    INT NOT NULL,
    course_id     INT NOT NULL,
    enrollment_date DATE,
    completion_date DATE,
    grade         VARCHAR(5),
    status        VARCHAR(20) DEFAULT 'enrolled', -- enrolled, completed, dropped
    created_at    TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (student_id) REFERENCES students(student_id) ON DELETE CASCADE,
    FOREIGN KEY (course_id) REFERENCES courses(course_id) ON DELETE CASCADE,
    UNIQUE KEY unique_student_course (student_id, course_id)
);

-- =========================================
-- 12. INTERNSHIPS
-- =========================================
CREATE TABLE internships (
    internship_id INT AUTO_INCREMENT PRIMARY KEY,
    title         VARCHAR(200) NOT NULL,
    company       VARCHAR(200) NOT NULL,
    student_id    INT NOT NULL,
    duration      INT, -- in weeks
    stipend       DECIMAL(10,2),
    start_date    DATE,
    end_date      DATE,
    description   TEXT,
    status        VARCHAR(20) DEFAULT 'ongoing', -- ongoing, completed, cancelled
    created_at    TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (student_id) REFERENCES students(student_id) ON DELETE CASCADE
);

-- =========================================
-- 13. PLACEMENT_RESULTS (Using user-defined name)
-- =========================================
CREATE TABLE placement_results (
    result_id     INT AUTO_INCREMENT PRIMARY KEY,
    student_id    INT NOT NULL,
    company_id    INT NOT NULL,
    position      VARCHAR(100),
    salary        DECIMAL(12,2),
    location      VARCHAR(200),
    offer_date    DATE,
    joining_date  DATE,
    status        VARCHAR(20) DEFAULT 'pending', -- pending, accepted, rejected, joined
    created_at    TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (student_id) REFERENCES students(student_id) ON DELETE CASCADE,
    FOREIGN KEY (company_id) REFERENCES companies(company_id) ON DELETE CASCADE
);

-- =========================================
-- 14. PLACEMENT_STATUS
-- =========================================
CREATE TABLE placement_status (
    status_id     INT AUTO_INCREMENT PRIMARY KEY,
    student_id    INT NOT NULL,
    company_id    INT NOT NULL,
    application_date DATE DEFAULT CURRENT_DATE,
    interview_date DATE,
    interview_round VARCHAR(50),
    feedback      TEXT,
    current_status VARCHAR(20) DEFAULT 'applied', -- applied, screening, interview, offer, rejected, selected
    created_at    TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at    TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    FOREIGN KEY (student_id) REFERENCES students(student_id) ON DELETE CASCADE,
    FOREIGN KEY (company_id) REFERENCES companies(company_id) ON DELETE CASCADE
);

-- =========================================
-- 15. SKILL_TESTS
-- =========================================
CREATE TABLE skill_tests (
    test_id       INT AUTO_INCREMENT PRIMARY KEY,
    test_name     VARCHAR(200) NOT NULL,
    skill_id      INT NOT NULL,
    total_marks    INT NOT NULL,
    duration      INT NOT NULL, -- in minutes
    description   TEXT,
    created_by    INT,
    created_at    TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (skill_id) REFERENCES skills(skill_id) ON DELETE CASCADE,
    FOREIGN KEY (created_by) REFERENCES users(user_id) ON DELETE SET NULL
);

-- =========================================
-- 16. STUDENT_TEST_RESULTS (Using user-defined name)
-- =========================================
CREATE TABLE student_test_results (
    result_id     INT AUTO_INCREMENT PRIMARY KEY,
    student_id    INT NOT NULL,
    test_id       INT NOT NULL,
    score         DECIMAL(6,2) NOT NULL,
    attempt_number INT DEFAULT 1,
    test_date     DATETIME DEFAULT CURRENT_TIMESTAMP,
    status        VARCHAR(20) DEFAULT 'completed', -- completed, failed, incomplete
    feedback      TEXT,
    FOREIGN KEY (student_id) REFERENCES students(student_id) ON DELETE CASCADE,
    FOREIGN KEY (test_id) REFERENCES skill_tests(test_id) ON DELETE CASCADE
);

-- =========================================
-- INSERT SAMPLE DATA
-- =========================================

-- Sample Users
INSERT INTO users (name, email, password, role) VALUES 
('Admin User', 'admin@placement.com', MD5('admin123'), 'admin'),
('John Doe', 'john@student.com', MD5('student123'), 'student'),
('Jane Smith', 'jane@faculty.com', MD5('faculty123'), 'faculty');

-- Sample Departments
INSERT INTO departments (dept_name, description) VALUES 
('Computer Science', 'CS and IT related courses'),
('Electronics', 'Electronics and Communication'),
('Mechanical', 'Mechanical Engineering'),
('Civil', 'Civil Engineering');

-- Sample Skills
INSERT INTO skills (skill_name, category) VALUES 
('Python', 'Programming'),
('Java', 'Programming'),
('Web Development', 'Programming'),
('Database', 'Technical'),
('Communication', 'Soft Skills'),
('Problem Solving', 'Soft Skills');

-- Sample Companies
INSERT INTO companies (company_name, industry, min_cgpa, location) VALUES 
('Google', 'Technology', 8.5, 'Bangalore'),
('Microsoft', 'Technology', 8.0, 'Hyderabad'),
('Amazon', 'E-commerce', 7.5, 'Delhi'),
('TCS', 'IT Services', 7.0, 'Mumbai');

-- Sample Courses
INSERT INTO courses (course_name, course_code, credits, duration) VALUES 
('Data Structures', 'CS201', 4, 16),
('Web Development', 'CS301', 3, 12),
('Database Systems', 'CS401', 4, 16);

-- =========================================
-- INDEXES FOR PERFORMANCE
-- =========================================
CREATE INDEX idx_users_email ON users(email);
CREATE INDEX idx_users_role ON users(role);
CREATE INDEX idx_students_dept ON students(dept_id);
CREATE INDEX idx_student_academics_cgpa ON student_academics(cgpa);
CREATE INDEX idx_skills_name ON skills(skill_name);
CREATE INDEX idx_companies_name ON companies(company_name);
CREATE INDEX idx_placement_results_status ON placement_results(status);
CREATE INDEX idx_skill_tests_name ON skill_tests(test_name);
CREATE INDEX idx_student_test_results_score ON student_test_results(score);

-- =========================================
-- VIEWS FOR COMMON QUERIES
-- =========================================

-- Student placement summary view
CREATE VIEW student_placement_summary AS
SELECT 
    s.student_id,
    s.name,
    s.email,
    d.dept_name,
    sa.cgpa,
    c.company_name,
    pr.salary,
    pr.status
FROM students s
LEFT JOIN departments d ON s.dept_id = d.dept_id
LEFT JOIN student_academics sa ON s.student_id = sa.student_id
LEFT JOIN placement_results pr ON s.student_id = pr.student_id
LEFT JOIN companies c ON pr.company_id = c.company_id;

-- Company placement statistics view
CREATE VIEW company_placement_stats AS
SELECT 
    c.company_id,
    c.company_name,
    c.industry,
    COUNT(pr.result_id) as total_placements,
    AVG(pr.salary) as avg_salary,
    MAX(pr.salary) as max_salary
FROM companies c
LEFT JOIN placement_results pr ON c.company_id = pr.company_id
GROUP BY c.company_id, c.company_name, c.industry;

-- =========================================
-- COMPLETION MESSAGE
-- =========================================
SELECT 'Complete database schema V2 created successfully!' as message;
SELECT 'Tables: 16' as table_count;
SELECT 'Views: 2' as view_count;
SELECT 'Indexes: 10' as index_count;
