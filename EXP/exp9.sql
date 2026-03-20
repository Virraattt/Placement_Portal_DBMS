USE placement_system;

-- Q1: View top CGPA students
CREATE VIEW v_top_students AS
SELECT student_id, name, cgpa, dept_id
FROM students
WHERE cgpa >= 8.0;

-- Q2: View student placements
CREATE VIEW v_student_placements AS
SELECT
    p.result_id,
    s.student_id,
    s.name AS student_name,
    c.company_name,
    p.status
FROM placement_offers p
JOIN students s  ON p.student_id = s.student_id
JOIN companies c ON p.company_id = c.company_id;

-- Q3: View student internships
CREATE VIEW v_student_internships AS
SELECT
    i.internship_id,
    s.student_id,
    s.name AS student_name,
    c.company_name,
    i.duration_months,
    i.stipend
FROM internships i
JOIN students s  ON i.student_id = s.student_id
JOIN companies c ON i.company_id = c.company_id;

-- Q4: View student skills with skill names
CREATE VIEW v_student_skills AS
SELECT
    s.student_id,
    s.name AS student_name,
    sk.skill_name,
    ss.proficiency
FROM students s
JOIN student_skills ss ON s.student_id = ss.student_id
JOIN skills sk        ON ss.skill_id   = sk.skill_id;

-- Q5: View department CGPA summary
CREATE VIEW v_dept_cgpa_summary AS
SELECT
    d.dept_id,
    d.dept_name,
    COUNT(s.student_id) AS student_count,
    AVG(s.cgpa)         AS avg_cgpa
FROM departments d
LEFT JOIN students s ON d.dept_id = s.dept_id
GROUP BY d.dept_id, d.dept_name;

-- Q6: Select from v_top_students
SELECT * FROM v_top_students;

-- Q7: Selected offers from v_student_placements
SELECT *
FROM v_student_placements
WHERE status = 'Selected';

-- Q8: Sequence-like table for demo
CREATE TABLE seq_dummy (
    id INT AUTO_INCREMENT PRIMARY KEY
);

-- Q9: Get next sequence value
INSERT INTO seq_dummy VALUES ();
SELECT LAST_INSERT_ID() AS next_val;

-- Q10: Index on placement_status.status
CREATE INDEX idx_ps_status ON placement_status(status);

-- Q11: Drop v_top_students
DROP VIEW IF EXISTS v_top_students;

-- Q12: Drop v_student_placements
DROP VIEW IF EXISTS v_student_placements;

-- Q13: Drop idx_ps_status
DROP INDEX idx_ps_status ON placement_status;

-- Q14: Show all views
SHOW FULL TABLES
WHERE TABLE_TYPE = 'VIEW';

-- Q15: Drop seq_dummy
DROP TABLE IF EXISTS seq_dummy;
