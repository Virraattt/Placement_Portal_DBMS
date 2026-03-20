-- Q1: List all tables you created
SHOW TABLES;

-- Q2: Describe the structure of the students table
DESC students;

-- Q3: Create a backup table for students
CREATE TABLE students_backup AS
SELECT * FROM students;

-- Q4: Add a NOT NULL constraint to skills.skill_name
ALTER TABLE skills
MODIFY skill_name VARCHAR(50) NOT NULL;

-- Q5: Add a new column 'phone' to students
ALTER TABLE students
ADD phone VARCHAR(15);

-- Q6: Increase size of departments.dept_name to 100
ALTER TABLE departments
MODIFY dept_name VARCHAR(100) NOT NULL;

-- Q7: Rename table placement_results to placement_offers
RENAME TABLE placement_results TO placement_offers;

-- Q8: Add a column 'offer_date' to placement_offers
ALTER TABLE placement_offers
ADD offer_date DATE;

-- Q9: Drop column 'phone' from students
ALTER TABLE students
DROP COLUMN phone;

-- Q10: Remove all rows from login_logs but keep structure
TRUNCATE TABLE login_logs;

-- Q11: Add a comment on table internships
ALTER TABLE internships
COMMENT = 'Internship details for students';

-- Q12: Create a view-friendly copy: high_cgpa_students
CREATE TABLE high_cgpa_students AS
SELECT * FROM students
WHERE cgpa >= 8.0;

-- Q13: Drop the backup table students_backup
DROP TABLE IF EXISTS students_backup;

-- Q14: Create an index on students.cgpa
CREATE INDEX idx_students_cgpa ON students(cgpa);

-- Q15: Drop index idx_students_cgpa
DROP INDEX idx_students_cgpa ON students;
