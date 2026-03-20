CREATE DATABASE IF NOT EXISTS placement_system;
USE placement_system;

-- Drop for re-run safety
DROP TABLE IF EXISTS login_log, feedback, resume, internship,
student_test_result, skill_test, interview_result, interview_round,
placement_result, student_course, company_skill, student_skill,
course, company, skill, student, department;

-- 1. Department
CREATE TABLE department (
    dept_id INT AUTO_INCREMENT PRIMARY KEY,
    dept_name VARCHAR(50)
);

-- 2. Student
CREATE TABLE student (
    student_id INT AUTO_INCREMENT PRIMARY KEY,
    name VARCHAR(50),
    cgpa FLOAT,
    email VARCHAR(50) UNIQUE,
    dept_id INT,
    FOREIGN KEY (dept_id) REFERENCES department(dept_id) ON DELETE CASCADE
);

-- 3. Skill
CREATE TABLE skill (
    skill_id INT AUTO_INCREMENT PRIMARY KEY,
    skill_name VARCHAR(50) UNIQUE
);

-- 4. Company
CREATE TABLE company (
    company_id INT AUTO_INCREMENT PRIMARY KEY,
    company_name VARCHAR(50),
    min_cgpa FLOAT
);

-- 5. Course
CREATE TABLE course (
    course_id INT AUTO_INCREMENT PRIMARY KEY,
    course_name VARCHAR(50),
    dept_id INT,
    FOREIGN KEY (dept_id) REFERENCES department(dept_id) ON DELETE CASCADE
);

-- 6. Student_Skill (M:N)
CREATE TABLE student_skill (
    student_id INT,
    skill_id INT,
    proficiency INT,
    PRIMARY KEY (student_id, skill_id),
    FOREIGN KEY (student_id) REFERENCES student(student_id) ON DELETE CASCADE,
    FOREIGN KEY (skill_id) REFERENCES skill(skill_id) ON DELETE CASCADE
);

-- 7. Company_Skill (M:N)
CREATE TABLE company_skill (
    company_id INT,
    skill_id INT,
    PRIMARY KEY (company_id, skill_id),
    FOREIGN KEY (company_id) REFERENCES company(company_id) ON DELETE CASCADE,
    FOREIGN KEY (skill_id) REFERENCES skill(skill_id) ON DELETE CASCADE
);

-- 8. Student_Course (M:N)
CREATE TABLE student_course (
    student_id INT,
    course_id INT,
    grade CHAR(2),
    PRIMARY KEY (student_id, course_id),
    FOREIGN KEY (student_id) REFERENCES student(student_id) ON DELETE CASCADE,
    FOREIGN KEY (course_id) REFERENCES course(course_id) ON DELETE CASCADE
);

-- 9. Placement_Result
CREATE TABLE placement_result (
    result_id INT AUTO_INCREMENT PRIMARY KEY,
    student_id INT,
    company_id INT,
    rank_no INT,
    status VARCHAR(20),
    FOREIGN KEY (student_id) REFERENCES student(student_id) ON DELETE CASCADE,
    FOREIGN KEY (company_id) REFERENCES company(company_id) ON DELETE CASCADE
);

-- 10. Interview_Round
CREATE TABLE interview_round (
    round_id INT AUTO_INCREMENT PRIMARY KEY,
    company_id INT,
    round_name VARCHAR(50),
    FOREIGN KEY (company_id) REFERENCES company(company_id) ON DELETE CASCADE
);

-- 11. Interview_Result
CREATE TABLE interview_result (
    student_id INT,
    round_id INT,
    result VARCHAR(20),
    PRIMARY KEY (student_id, round_id),
    FOREIGN KEY (student_id) REFERENCES student(student_id) ON DELETE CASCADE,
    FOREIGN KEY (round_id) REFERENCES interview_round(round_id) ON DELETE CASCADE
);

-- 12. Skill_Test
CREATE TABLE skill_test (
    test_id INT AUTO_INCREMENT PRIMARY KEY,
    skill_id INT,
    total_marks INT,
    FOREIGN KEY (skill_id) REFERENCES skill(skill_id) ON DELETE CASCADE
);

-- 13. Student_Test_Result
CREATE TABLE student_test_result (
    student_id INT,
    test_id INT,
    marks_scored INT,
    PRIMARY KEY (student_id, test_id),
    FOREIGN KEY (student_id) REFERENCES student(student_id) ON DELETE CASCADE,
    FOREIGN KEY (test_id) REFERENCES skill_test(test_id) ON DELETE CASCADE
);

-- 14. Internship
CREATE TABLE internship (
    internship_id INT AUTO_INCREMENT PRIMARY KEY,
    student_id INT,
    duration_months INT,
    stipend INT,
    FOREIGN KEY (student_id) REFERENCES student(student_id) ON DELETE CASCADE
);

-- 15. Resume
CREATE TABLE resume (
    resume_id INT AUTO_INCREMENT PRIMARY KEY,
    student_id INT,
    file_name VARCHAR(100),
    upload_date DATE,
    FOREIGN KEY (student_id) REFERENCES student(student_id) ON DELETE CASCADE
);
