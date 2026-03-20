USE placement_system;

-- Q1: Insert some departments
INSERT INTO departments (dept_name) VALUES
('CSE'), ('ECE'), ('Mechanical'), ('IT');

-- Q2: Insert some skills
INSERT INTO skills (skill_name) VALUES
('SQL'), ('Java'), ('Python'), ('Data Structures');

-- Q3: Insert companies
INSERT INTO companies (company_name, min_cgpa) VALUES
('TCS', 7.0), ('Infosys', 7.5), ('Google', 8.5);

-- Q4: Insert one student
INSERT INTO students (name, cgpa, email, dept_id)
VALUES ('Arun Kumar', 8.2, 'arun@srmist.edu', 1);

-- Q5: Insert more students
INSERT INTO students (name, cgpa, email, dept_id) VALUES
('Bhavana', 7.5, 'bhavana@srmist.edu', 1),
('Charles', 8.8, 'charles@srmist.edu', 2);

-- Q6: Map student 1 to skills
INSERT INTO student_skills (student_id, skill_id, proficiency) VALUES
(1, 1, 4),
(1, 2, 5);

-- Q7: Update CGPA of student 1
UPDATE students
SET cgpa = 8.5
WHERE student_id = 1;

-- Q8: Increase Google min_cgpa
UPDATE companies
SET min_cgpa = min_cgpa + 0.2
WHERE company_name = 'Google';

-- Q9: Delete student Charles
DELETE FROM students
WHERE name = 'Charles';

-- Q10: Copy CSE students with CGPA ≥ 8 into high_cgpa_students
INSERT INTO high_cgpa_students
SELECT * FROM students
WHERE dept_id = 1 AND cgpa >= 8.0;

-- Q11: Transaction – update then rollback
START TRANSACTION;
UPDATE students
SET cgpa = cgpa + 0.1
WHERE dept_id = 1;
ROLLBACK;

-- Q12: Transaction – update then commit
START TRANSACTION;
UPDATE students
SET cgpa = cgpa + 0.05
WHERE dept_id = 1;
COMMIT;

-- Q13: Insert a user
INSERT INTO users (username, password, role)
VALUES ('placement_officer', 'securepass', 'officer');

-- Q14: Insert a login log for that user
INSERT INTO login_logs (user_id)
SELECT user_id FROM users
WHERE username = 'placement_officer';

-- Q15: Select all students
SELECT * FROM students;
