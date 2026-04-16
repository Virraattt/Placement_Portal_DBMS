-- =========================================
-- CRITERION 1: CONSTRAINTS, AGGREGATE FUNCTIONS & SET OPERATIONS
-- 21CSC205P Database Management Systems - Review 2
-- Placement Portal Project
-- =========================================

USE placement_system;

-- =========================================
-- SECTION A: CONSTRAINTS DEMONSTRATION
-- =========================================

-- 1. PRIMARY KEY Constraint (already in schema, explicitly shown here)
-- Every table has a primary key e.g. students.student_id

-- 2. FOREIGN KEY Constraint (already in schema, explicitly shown here)
-- students.dept_id references departments.dept_id

-- 3. NOT NULL Constraint Demo – adding a check
-- ALTER TABLE students MODIFY COLUMN name VARCHAR(50) NOT NULL;

-- 4. UNIQUE Constraint Demo
ALTER TABLE students MODIFY COLUMN email VARCHAR(100) UNIQUE NOT NULL;

-- 5. CHECK Constraint – CGPA must be between 0 and 10
ALTER TABLE student_academics
    ADD CONSTRAINT chk_cgpa CHECK (cgpa >= 0.0 AND cgpa <= 10.0);

-- 6. CHECK Constraint – proficiency must be 1 to 5
ALTER TABLE student_skills
    ADD CONSTRAINT chk_proficiency CHECK (proficiency BETWEEN 1 AND 5);

-- 7. CHECK Constraint – placement status values
ALTER TABLE placement_results
    ADD CONSTRAINT chk_status CHECK (status IN ('pending','accepted','rejected','joined'));

-- 8. DEFAULT Constraint Demo
ALTER TABLE placement_status
    MODIFY COLUMN current_status VARCHAR(20) DEFAULT 'applied';

-- =========================================
-- SECTION B: AGGREGATE FUNCTIONS
-- =========================================

-- B1. COUNT – Total number of students
SELECT COUNT(*) AS total_students FROM students;

-- B2. COUNT DISTINCT – Unique departments with students
SELECT COUNT(DISTINCT dept_id) AS departments_with_students FROM students;

-- B3. AVG – Average CGPA of all students
SELECT ROUND(AVG(sa.cgpa), 2) AS average_cgpa
FROM student_academics sa;

-- B4. MAX & MIN – Highest and lowest CGPA
SELECT
    MAX(sa.cgpa) AS highest_cgpa,
    MIN(sa.cgpa) AS lowest_cgpa
FROM student_academics sa;

-- B5. SUM – Total stipend paid across all internships
SELECT SUM(stipend) AS total_stipend_paid FROM internships;

-- B6. GROUP BY – Number of students per department
SELECT
    d.dept_name,
    COUNT(s.student_id) AS student_count
FROM departments d
LEFT JOIN students s ON d.dept_id = s.dept_id
GROUP BY d.dept_id, d.dept_name
ORDER BY student_count DESC;

-- B7. GROUP BY with AVG – Average CGPA per department
SELECT
    d.dept_name,
    ROUND(AVG(sa.cgpa), 2) AS avg_cgpa,
    COUNT(s.student_id) AS num_students
FROM departments d
JOIN students s ON d.dept_id = s.dept_id
JOIN student_academics sa ON s.student_id = sa.student_id
GROUP BY d.dept_id, d.dept_name
ORDER BY avg_cgpa DESC;

-- B8. HAVING – Departments where average CGPA > 7.5
SELECT
    d.dept_name,
    ROUND(AVG(sa.cgpa), 2) AS avg_cgpa
FROM departments d
JOIN students s ON d.dept_id = s.dept_id
JOIN student_academics sa ON s.student_id = sa.student_id
GROUP BY d.dept_id, d.dept_name
HAVING AVG(sa.cgpa) > 7.5
ORDER BY avg_cgpa DESC;

-- B9. HAVING – Companies with more than 5 placements
SELECT
    c.company_name,
    COUNT(pr.result_id) AS total_placements,
    ROUND(AVG(pr.salary), 2) AS avg_salary
FROM companies c
JOIN placement_results pr ON c.company_id = pr.company_id
GROUP BY c.company_id, c.company_name
HAVING COUNT(pr.result_id) > 5
ORDER BY total_placements DESC;

-- B10. GROUP BY with MAX salary per company
SELECT
    c.company_name,
    MAX(pr.salary)  AS max_salary,
    MIN(pr.salary)  AS min_salary,
    COUNT(pr.result_id) AS offers_made
FROM companies c
LEFT JOIN placement_results pr ON c.company_id = pr.company_id
GROUP BY c.company_id, c.company_name;

-- =========================================
-- SECTION C: SET OPERATIONS
-- =========================================

-- C1. UNION – Combined list of all student emails and company contact emails
SELECT email AS contact_email, 'Student' AS source
FROM students
UNION
SELECT contact_email, 'Company' AS source
FROM companies
WHERE contact_email IS NOT NULL
ORDER BY source, contact_email;

-- C2. UNION ALL – All placement outcomes (accepted + rejected) with status
SELECT student_id, company_id, 'placement_results' AS tbl, status
FROM placement_results
UNION ALL
SELECT student_id, company_id, 'placement_status' AS tbl, current_status AS status
FROM placement_status
ORDER BY student_id;

-- C3. INTERSECT (Simulated with INNER JOIN) –
-- Students who have BOTH internship experience AND a placement result
SELECT DISTINCT s.student_id, s.name
FROM students s
WHERE s.student_id IN (SELECT student_id FROM internships)
  AND s.student_id IN (SELECT student_id FROM placement_results);

-- C4. EXCEPT / MINUS (Simulated with LEFT JOIN + IS NULL) –
-- Students who applied but were NOT selected
SELECT DISTINCT s.student_id, s.name, s.email
FROM students s
JOIN placement_status ps ON s.student_id = ps.student_id
WHERE ps.current_status = 'applied'
  AND s.student_id NOT IN (
      SELECT student_id FROM placement_results WHERE status = 'accepted'
  );

-- C5. UNION – Students eligible for placement UNION students already placed
SELECT s.student_id, s.name, 'Eligible' AS placement_flag
FROM students s
JOIN student_academics sa ON s.student_id = sa.student_id
JOIN companies c ON sa.cgpa >= c.min_cgpa
WHERE s.student_id NOT IN (SELECT student_id FROM placement_results)
UNION
SELECT s.student_id, s.name, 'Placed' AS placement_flag
FROM students s
JOIN placement_results pr ON s.student_id = pr.student_id
WHERE pr.status = 'accepted'
ORDER BY placement_flag, student_id;
