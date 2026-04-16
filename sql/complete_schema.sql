-- =========================================
-- COMPLETE PLACEMENT SYSTEM DATABASE SCHEMA
-- =========================================

-- Create Database
CREATE DATABASE IF NOT EXISTS placement_system_er;
USE placement_system_er;

-- =========================================
-- DROP EXISTING TABLES (RE-RUN FRIENDLY)
-- =========================================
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

-- =========================================
-- 1. STUDENT_DETAILS
-- =========================================
CREATE TABLE student_details (
    userid          INT AUTO_INCREMENT PRIMARY KEY,
    name            VARCHAR(50)  NOT NULL,
    email           VARCHAR(100) NOT NULL UNIQUE,
    password        VARCHAR(100) NOT NULL,
    address         VARCHAR(200),
    branch          VARCHAR(50),
    mobile          VARCHAR(20),
    mother_name     VARCHAR(50),
    father_name     VARCHAR(50),
    father_phone    VARCHAR(20),
    mother_phone    VARCHAR(20),
    pincode         VARCHAR(10),
    passout_yr      INT,
    roll_no         VARCHAR(20),
    parents_details VARCHAR(200),
    created_at      TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- =========================================
-- 2. STUDENT_ACADEMICS
-- =========================================
CREATE TABLE student_academics (
    userid        INT PRIMARY KEY,
    tenth_board   VARCHAR(50),
    tenth_mark    DECIMAL(5,2),
    twelfth_board VARCHAR(50),
    twelfth_mark  DECIMAL(5,2),
    diploma_cgpa  DECIMAL(4,2),
    backlogs      INT DEFAULT 0,
    cgpa          DECIMAL(4,2),
    FOREIGN KEY (userid) REFERENCES student_details(userid) ON DELETE CASCADE
);

-- =========================================
-- 3. COMPANY
-- =========================================
CREATE TABLE company (
    company_id    INT AUTO_INCREMENT PRIMARY KEY,
    company_name  VARCHAR(100) NOT NULL UNIQUE,
    branch        VARCHAR(50),
    cgpa          DECIMAL(4,2),
    backlogs      INT DEFAULT 0,
    addl_criteria VARCHAR(200),
    c_url         VARCHAR(200),
    details       VARCHAR(300),
    result        VARCHAR(100),
    question      VARCHAR(300),
    date          DATE,
    created_at    TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- =========================================
-- 4. STUDENT_PLACEMENT_DETAILS
-- =========================================
CREATE TABLE student_placement_details (
    placement_id INT AUTO_INCREMENT PRIMARY KEY,
    userid       INT NOT NULL,
    company_id   INT NOT NULL,
    year         INT,
    salary       INT,
    created_at   TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (userid)     REFERENCES student_details(userid) ON DELETE CASCADE,
    FOREIGN KEY (company_id) REFERENCES company(company_id) ON DELETE CASCADE,
    UNIQUE KEY unique_student_company (userid, company_id)
);

-- =========================================
-- 5. FACULTY
-- =========================================
CREATE TABLE faculty (
    staff_userid INT AUTO_INCREMENT PRIMARY KEY,
    name         VARCHAR(50)  NOT NULL,
    email        VARCHAR(100) NOT NULL UNIQUE,
    password     VARCHAR(100) NOT NULL,
    branch       VARCHAR(50),
    phone_no     VARCHAR(20),
    role         VARCHAR(30) DEFAULT 'staff', -- coordinator / HOD / staff
    created_at   TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- =========================================
-- 6. FACULTY_VIEWS_PLACEMENT
-- =========================================
CREATE TABLE faculty_views_placement (
    staff_userid INT,
    placement_id INT,
    viewed_on    DATETIME DEFAULT CURRENT_TIMESTAMP,
    PRIMARY KEY (staff_userid, placement_id),
    FOREIGN KEY (staff_userid) REFERENCES faculty(staff_userid) ON DELETE CASCADE,
    FOREIGN KEY (placement_id) REFERENCES student_placement_details(placement_id) ON DELETE CASCADE
);

-- =========================================
-- 7. DEPARTMENT
-- =========================================
CREATE TABLE department (
    dept_id      INT AUTO_INCREMENT PRIMARY KEY,
    dept_name    VARCHAR(50) NOT NULL UNIQUE,
    created_at   TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- =========================================
-- 8. SKILL
-- =========================================
CREATE TABLE skill (
    skill_id     INT AUTO_INCREMENT PRIMARY KEY,
    skill_name   VARCHAR(50) NOT NULL UNIQUE,
    created_at   TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- =========================================
-- 9. STUDENT_SKILL
-- =========================================
CREATE TABLE student_skill (
    student_id   INT NOT NULL,
    skill_id     INT NOT NULL,
    proficiency  INT DEFAULT 1, -- 1-5 scale
    PRIMARY KEY (student_id, skill_id),
    FOREIGN KEY (student_id) REFERENCES student_details(userid) ON DELETE CASCADE,
    FOREIGN KEY (skill_id) REFERENCES skill(skill_id) ON DELETE CASCADE
);

-- =========================================
-- 10. COMPANY_SKILL
-- =========================================
CREATE TABLE company_skill (
    company_id   INT NOT NULL,
    skill_id     INT NOT NULL,
    PRIMARY KEY (company_id, skill_id),
    FOREIGN KEY (company_id) REFERENCES company(company_id) ON DELETE CASCADE,
    FOREIGN KEY (skill_id) REFERENCES skill(skill_id) ON DELETE CASCADE
);

-- =========================================
-- 11. INTERVIEW_ROUND
-- =========================================
CREATE TABLE interview_round (
    round_id     INT AUTO_INCREMENT PRIMARY KEY,
    round_name   VARCHAR(100) NOT NULL,
    company_id   INT NOT NULL,
    created_at   TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (company_id) REFERENCES company(company_id) ON DELETE CASCADE
);

-- =========================================
-- 12. PLACEMENT_RESULT (for legacy compatibility)
-- =========================================
CREATE TABLE placement_result (
    result_id    INT AUTO_INCREMENT PRIMARY KEY,
    student_id   INT NOT NULL,
    company_id   INT NOT NULL,
    rank_no      INT,
    status       VARCHAR(50) DEFAULT 'Pending',
    created_at   TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (student_id) REFERENCES student_details(userid) ON DELETE CASCADE,
    FOREIGN KEY (company_id) REFERENCES company(company_id) ON DELETE CASCADE
);

-- =========================================
-- INSERT SAMPLE DATA
-- =========================================

-- Departments
INSERT INTO department (dept_name) VALUES 
('CSE'), ('IT'), ('ECE'), ('EEE'), ('MECH'), ('Civil'), ('Chemical');

-- Skills
INSERT INTO skill (skill_name) VALUES 
('Python'), ('Java'), ('C++'), ('JavaScript'), ('React'), 
('Node.js'), ('SQL'), ('MongoDB'), ('AWS'), ('Docker'),
('Machine Learning'), ('Data Analysis'), ('Communication'), 
('Problem Solving'), ('Team Work');

-- Sample Faculty
INSERT INTO faculty (name, email, password, branch, phone_no, role) VALUES 
('Dr. Smith', 'smith@college.edu', 'password123', 'CSE', '9876543210', 'HOD'),
('Prof. Johnson', 'johnson@college.edu', 'password123', 'IT', '9876543211', 'coordinator'),
('Ms. Williams', 'williams@college.edu', 'password123', 'ECE', '9876543212', 'staff');

-- Sample Companies
INSERT INTO company (company_name, branch, cgpa, backlogs, addl_criteria, c_url, details) VALUES 
('Google', 'CSE', 8.5, 0, 'Strong problem solving skills', 'https://google.com', 'Tech giant'),
('Microsoft', 'IT', 8.0, 1, 'Good communication', 'https://microsoft.com', 'Software company'),
('Amazon', 'CSE', 7.5, 2, 'Cloud knowledge preferred', 'https://amazon.com', 'E-commerce giant');

-- Sample Students
INSERT INTO student_details (name, email, password, branch, mobile, passout_yr, roll_no) VALUES 
('Alice Johnson', 'alice@college.edu', 'password123', 'CSE', '9876543213', 2024, 'CSE001'),
('Bob Smith', 'bob@college.edu', 'password123', 'IT', '9876543214', 2024, 'IT001'),
('Charlie Brown', 'charlie@college.edu', 'password123', 'ECE', '9876543215', 2024, 'ECE001');

-- Sample Student Academics
INSERT INTO student_academics (userid, tenth_mark, twelfth_mark, cgpa, backlogs) VALUES 
(1, 95.5, 92.3, 8.7, 0),
(2, 89.2, 87.8, 8.2, 1),
(3, 91.8, 89.5, 7.9, 0);

-- Sample Placement Details
INSERT INTO student_placement_details (userid, company_id, year, salary) VALUES 
(1, 1, 2024, 2500000),
(2, 2, 2024, 1800000),
(3, 3, 2024, 2000000);

-- =========================================
-- INDEXES FOR PERFORMANCE
-- =========================================
CREATE INDEX idx_student_details_email ON student_details(email);
CREATE INDEX idx_student_details_branch ON student_details(branch);
CREATE INDEX idx_student_academics_cgpa ON student_academics(cgpa);
CREATE INDEX idx_company_name ON company(company_name);
CREATE INDEX idx_company_branch ON company(branch);
CREATE INDEX idx_placement_year ON student_placement_details(year);
CREATE INDEX idx_placement_salary ON student_placement_details(salary);
CREATE INDEX idx_faculty_email ON faculty(email);
CREATE INDEX idx_faculty_role ON faculty(role);

-- =========================================
-- VIEWS FOR COMMON QUERIES
-- =========================================

-- View for student placement summary
CREATE VIEW student_placement_summary AS
SELECT 
    sd.userid,
    sd.name,
    sd.email,
    sd.branch,
    sa.cgpa,
    sa.backlogs,
    c.company_name,
    spd.year,
    spd.salary
FROM student_details sd
LEFT JOIN student_academics sa ON sd.userid = sa.userid
LEFT JOIN student_placement_details spd ON sd.userid = spd.userid
LEFT JOIN company c ON spd.company_id = c.company_id;

-- View for company placement statistics
CREATE VIEW company_placement_stats AS
SELECT 
    c.company_id,
    c.company_name,
    c.branch,
    c.cgpa as min_cgpa_required,
    COUNT(spd.placement_id) as total_placements,
    AVG(spd.salary) as avg_salary,
    MAX(spd.salary) as max_salary
FROM company c
LEFT JOIN student_placement_details spd ON c.company_id = spd.company_id
GROUP BY c.company_id, c.company_name, c.branch, c.cgpa;

-- =========================================
-- STORED PROCEDURES
-- =========================================

DELIMITER //

-- Procedure to get eligible students for a company
CREATE PROCEDURE GetEligibleStudents(IN company_id_param INT)
BEGIN
    SELECT 
        sd.userid,
        sd.name,
        sd.email,
        sd.branch,
        sa.cgpa,
        sa.backlogs
    FROM student_details sd
    JOIN student_academics sa ON sd.userid = sa.userid
    WHERE sa.cgpa >= (SELECT cgpa FROM company WHERE company_id = company_id_param)
    AND sa.backlogs <= (SELECT backlogs FROM company WHERE company_id = company_id_param)
    AND sd.branch = (SELECT branch FROM company WHERE company_id = company_id_param)
    AND sd.userid NOT IN (
        SELECT userid FROM student_placement_details WHERE company_id = company_id_param
    )
    ORDER BY sa.cgpa DESC;
END //

-- Procedure to log faculty placement view
CREATE PROCEDURE LogFacultyView(IN staff_id INT, IN placement_id_param INT)
BEGIN
    INSERT INTO faculty_views_placement (staff_userid, placement_id, viewed_on)
    VALUES (staff_id, placement_id_param, NOW())
    ON DUPLICATE KEY UPDATE viewed_on = NOW();
END //

DELIMITER ;

-- =========================================
-- TRIGGERS
-- =========================================

-- Trigger to update faculty view timestamp
DELIMITER //
CREATE TRIGGER update_faculty_view_timestamp
BEFORE INSERT ON faculty_views_placement
FOR EACH ROW
BEGIN
    IF EXISTS (
        SELECT 1 FROM faculty_views_placement 
        WHERE staff_userid = NEW.staff_userid AND placement_id = NEW.placement_id
    ) THEN
        SET NEW.viewed_on = NOW();
    END IF;
END //
DELIMITER ;

-- =========================================
-- COMPLETION MESSAGE
-- =========================================
SELECT 'Database schema created successfully!' as message;
SELECT 'Tables: 12' as table_count;
SELECT 'Views: 2' as view_count;
SELECT 'Procedures: 2' as procedure_count;
SELECT 'Indexes: 8' as index_count;
