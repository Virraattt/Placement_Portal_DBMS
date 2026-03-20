-- =========================================
-- DATABASE
-- =========================================
CREATE DATABASE IF NOT EXISTS placement_system_er;
USE placement_system_er;

-- =========================================
-- SAFE DROP (RE-RUN FRIENDLY)
-- =========================================
DROP TABLE IF EXISTS faculty_views_placement;
DROP TABLE IF EXISTS student_placement_details;
DROP TABLE IF EXISTS company;
DROP TABLE IF EXISTS student_academics;
DROP TABLE IF EXISTS faculty;
DROP TABLE IF EXISTS student_details;

-- =========================================
-- 1. STUDENT_DETAILS
--    (Student Details entity)
-- =========================================
CREATE TABLE student_details (
    userid          INT AUTO_INCREMENT PRIMARY KEY,
    name            VARCHAR(50)  NOT NULL,
    email           VARCHAR(100) NOT NULL,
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
    parents_details VARCHAR(200)
);

-- =========================================
-- 2. STUDENT_ACADEMICS
--    (Student Academics entity)
-- =========================================
CREATE TABLE student_academics (
    userid        INT PRIMARY KEY,
    tenth_board   VARCHAR(50),
    tenth_mark    DECIMAL(5,2),
    twelfth_board VARCHAR(50),
    twelfth_mark  DECIMAL(5,2),
    diploma_cgpa  DECIMAL(4,2),
    backlogs      INT,
    cgpa          DECIMAL(4,2),
    FOREIGN KEY (userid) REFERENCES student_details(userid)
);

-- =========================================
-- 3. COMPANY
--    (Company entity)
-- =========================================
CREATE TABLE company (
    company_id    INT AUTO_INCREMENT PRIMARY KEY,
    company_name  VARCHAR(100) NOT NULL,
    branch        VARCHAR(50),
    cgpa          DECIMAL(4,2),
    backlogs      INT,
    addl_criteria VARCHAR(200),
    c_url         VARCHAR(200),
    details       VARCHAR(300),
    result        VARCHAR(100),
    question      VARCHAR(300),
    date          DATE
);

-- =========================================
-- 4. STUDENT_PLACEMENT_DETAILS
--    (Student placement details entity)
-- =========================================
CREATE TABLE student_placement_details (
    placement_id INT AUTO_INCREMENT PRIMARY KEY,
    userid       INT NOT NULL,
    company_id   INT NOT NULL,
    year         INT,
    salary       INT,
    FOREIGN KEY (userid)     REFERENCES student_details(userid),
    FOREIGN KEY (company_id) REFERENCES company(company_id)
);

-- =========================================
-- 5. FACULTY
--    (Faculty entity)
-- =========================================
CREATE TABLE faculty (
    staff_userid INT AUTO_INCREMENT PRIMARY KEY,
    name         VARCHAR(50)  NOT NULL,
    email        VARCHAR(100) NOT NULL,
    password     VARCHAR(100) NOT NULL,
    branch       VARCHAR(50),
    phone_no     VARCHAR(20),
    role         VARCHAR(30)   -- coordinator / HOD / staff
);

-- =========================================
-- 6. FACULTY_VIEWS_PLACEMENT
--    (bottom "Views" diamond between Faculty and Student placement details)
-- =========================================
CREATE TABLE faculty_views_placement (
    staff_userid INT,
    placement_id INT,
    viewed_on    DATETIME DEFAULT CURRENT_TIMESTAMP,
    PRIMARY KEY (staff_userid, placement_id),
    FOREIGN KEY (staff_userid) REFERENCES faculty(staff_userid),
    FOREIGN KEY (placement_id) REFERENCES student_placement_details(placement_id)
);
