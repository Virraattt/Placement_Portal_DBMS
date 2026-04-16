-- DATABASE (PROJECT NAME)
CREATE DATABASE IF NOT EXISTS placement_system;
USE placement_system;

-- SAFE DROP (Extra unwanted tables from previous schema version)
DROP TABLE IF EXISTS company;
DROP TABLE IF EXISTS company_skill;
DROP TABLE IF EXISTS course;
DROP TABLE IF EXISTS department;
DROP TABLE IF EXISTS high_cgpa_students;
DROP TABLE IF EXISTS internship;
DROP TABLE IF EXISTS interview_result;
DROP TABLE IF EXISTS interview_round;
DROP TABLE IF EXISTS placement_offers;
DROP TABLE IF EXISTS placement_result;
DROP TABLE IF EXISTS resume;
DROP TABLE IF EXISTS skill;
DROP TABLE IF EXISTS skill_test;
DROP TABLE IF EXISTS student;
DROP TABLE IF EXISTS student_course;
DROP TABLE IF EXISTS student_skill;
DROP TABLE IF EXISTS student_test_result;
DROP TABLE IF EXISTS students_backup;

-- SAFE DROP (if you re-run)
DROP TABLE IF EXISTS student_test_results;
DROP TABLE IF EXISTS skill_tests;
DROP TABLE IF EXISTS placement_status;
DROP TABLE IF EXISTS login_logs;
DROP TABLE IF EXISTS users;
DROP TABLE IF EXISTS placement_results;
DROP TABLE IF EXISTS internships;
DROP TABLE IF EXISTS student_courses;
DROP TABLE IF EXISTS courses;
DROP TABLE IF EXISTS company_skills;
DROP TABLE IF EXISTS companies;
DROP TABLE IF EXISTS student_skills;
DROP TABLE IF EXISTS skills;
DROP TABLE IF EXISTS students;
DROP TABLE IF EXISTS departments;

-- 1. DEPARTMENTS
CREATE TABLE departments (
    dept_id   INT AUTO_INCREMENT PRIMARY KEY,
    dept_name VARCHAR(50) NOT NULL
);

-- 2. STUDENTS
CREATE TABLE students (
    student_id INT AUTO_INCREMENT PRIMARY KEY,
    name       VARCHAR(50) NOT NULL,
    cgpa       FLOAT,
    email      VARCHAR(100),
    dept_id    INT,
    FOREIGN KEY (dept_id) REFERENCES departments(dept_id)
);

-- 3. SKILLS
CREATE TABLE skills (
    skill_id   INT AUTO_INCREMENT PRIMARY KEY,
    skill_name VARCHAR(50) NOT NULL
);

-- 4. STUDENT_SKILLS  (M:N)
CREATE TABLE student_skills (
    student_id   INT,
    skill_id     INT,
    proficiency  INT,              -- 1–5 rating
    PRIMARY KEY (student_id, skill_id),
    FOREIGN KEY (student_id) REFERENCES students(student_id),
    FOREIGN KEY (skill_id)   REFERENCES skills(skill_id)
);

-- 5. COMPANIES
CREATE TABLE companies (
    company_id   INT AUTO_INCREMENT PRIMARY KEY,
    company_name VARCHAR(100) NOT NULL,
    min_cgpa     FLOAT
);

-- 6. COMPANY_SKILLS  (M:N)
CREATE TABLE company_skills (
    company_id INT,
    skill_id   INT,
    PRIMARY KEY (company_id, skill_id),
    FOREIGN KEY (company_id) REFERENCES companies(company_id),
    FOREIGN KEY (skill_id)   REFERENCES skills(skill_id)
);

-- 7. COURSES
CREATE TABLE courses (
    course_id   INT AUTO_INCREMENT PRIMARY KEY,
    course_name VARCHAR(100) NOT NULL,
    dept_id     INT,
    FOREIGN KEY (dept_id) REFERENCES departments(dept_id)
);

-- 8. STUDENT_COURSES  (M:N)
CREATE TABLE student_courses (
    student_id INT,
    course_id  INT,
    grade      CHAR(2),
    PRIMARY KEY (student_id, course_id),
    FOREIGN KEY (student_id) REFERENCES students(student_id),
    FOREIGN KEY (course_id)  REFERENCES courses(course_id)
);

-- 9. INTERNSHIPS
CREATE TABLE internships (
    internship_id    INT AUTO_INCREMENT PRIMARY KEY,
    student_id       INT,
    company_id       INT,
    duration_months  INT,
    stipend          INT,
    FOREIGN KEY (student_id) REFERENCES students(student_id),
    FOREIGN KEY (company_id) REFERENCES companies(company_id)
);

-- 10. PLACEMENT_RESULTS
CREATE TABLE placement_results (
    result_id  INT AUTO_INCREMENT PRIMARY KEY,
    student_id INT,
    company_id INT,
    rank_no    INT,
    status     VARCHAR(20),      -- Selected / Rejected / Waiting
    FOREIGN KEY (student_id) REFERENCES students(student_id),
    FOREIGN KEY (company_id) REFERENCES companies(company_id)
);

-- 11. USERS
CREATE TABLE users (
    user_id  INT AUTO_INCREMENT PRIMARY KEY,
    username VARCHAR(50) NOT NULL,
    password VARCHAR(100) NOT NULL,
    role     VARCHAR(20)         -- admin / officer / student
);

-- 12. LOGIN_LOGS
CREATE TABLE login_logs (
    log_id     INT AUTO_INCREMENT PRIMARY KEY,
    user_id    INT,
    login_time TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (user_id) REFERENCES users(user_id)
);

-- 13. PLACEMENT_STATUS
CREATE TABLE placement_status (
    status_id  INT AUTO_INCREMENT PRIMARY KEY,
    student_id INT,
    status     VARCHAR(30),      -- Applied / Selected / Rejected
    updated_on DATE,
    FOREIGN KEY (student_id) REFERENCES students(student_id)
);

-- 14. SKILL_TESTS
CREATE TABLE skill_tests (
    test_id     INT AUTO_INCREMENT PRIMARY KEY,
    skill_id    INT,
    total_marks INT,
    FOREIGN KEY (skill_id) REFERENCES skills(skill_id)
);

-- 15. STUDENT_TEST_RESULTS
CREATE TABLE student_test_results (
    student_id   INT,
    test_id      INT,
    marks_scored INT,
    PRIMARY KEY (student_id, test_id),
    FOREIGN KEY (student_id) REFERENCES students(student_id),
    FOREIGN KEY (test_id)    REFERENCES skill_tests(test_id)
);
