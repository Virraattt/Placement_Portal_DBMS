-- =========================================
-- CRITERION 2: COMPLEX QUERIES USING
--   SUBQUERIES, JOINS & VIEWS
-- 21CSC205P Database Management Systems - Review 2
-- Placement Portal Project
-- =========================================

USE placement_system;

-- =========================================
-- SECTION A: JOINS
-- =========================================

-- A1. INNER JOIN – Students with their department names and CGPA
SELECT
    s.student_id,
    s.name            AS student_name,
    s.email,
    d.dept_name,
    sa.cgpa
FROM students s
INNER JOIN departments d   ON s.dept_id     = d.dept_id
INNER JOIN student_academics sa ON s.student_id = sa.student_id
ORDER BY sa.cgpa DESC;

-- A2. LEFT JOIN – All students, showing placement result (NULL if not placed)
SELECT
    s.student_id,
    s.name                 AS student_name,
    d.dept_name,
    sa.cgpa,
    c.company_name,
    pr.salary,
    pr.status              AS placement_status
FROM students s
LEFT JOIN departments d        ON s.dept_id     = d.dept_id
LEFT JOIN student_academics sa ON s.student_id  = sa.student_id
LEFT JOIN placement_results pr ON s.student_id  = pr.student_id
LEFT JOIN companies c          ON pr.company_id = c.company_id
ORDER BY s.student_id;

-- A3. RIGHT JOIN – All companies, showing how many students they placed
SELECT
    c.company_name,
    c.industry,
    c.min_cgpa,
    COUNT(pr.result_id)       AS students_placed,
    ROUND(AVG(pr.salary), 2)  AS avg_salary_offered
FROM placement_results pr
RIGHT JOIN companies c ON pr.company_id = c.company_id
GROUP BY c.company_id, c.company_name, c.industry, c.min_cgpa
ORDER BY students_placed DESC;

-- A4. MULTIPLE INNER JOINs (3 tables) –
-- Students who appeared in skill tests, with skill name and score
SELECT
    s.name           AS student_name,
    sk.skill_name,
    st.test_name,
    str.score,
    st.total_marks,
    ROUND((str.score / st.total_marks) * 100, 2) AS percentage
FROM student_test_results str
INNER JOIN students   s  ON str.student_id = s.student_id
INNER JOIN skill_tests st ON str.test_id   = st.test_id
INNER JOIN skills     sk  ON st.skill_id   = sk.skill_id
ORDER BY percentage DESC;

-- A5. INNER JOIN + GROUP BY – Skills demanded by most companies
SELECT
    sk.skill_name,
    COUNT(cs.company_id) AS companies_requiring
FROM company_skills cs
INNER JOIN skills sk ON cs.skill_id = sk.skill_id
GROUP BY sk.skill_id, sk.skill_name
ORDER BY companies_requiring DESC;

-- A6. LEFT JOIN – Students with their internship details (if any)
SELECT
    s.student_id,
    s.name,
    sa.cgpa,
    i.title         AS internship_title,
    i.company       AS internship_company,
    i.stipend,
    i.status        AS internship_status
FROM students s
LEFT JOIN student_academics sa ON s.student_id = sa.student_id
LEFT JOIN internships i        ON s.student_id = i.student_id
ORDER BY s.student_id;

-- A7. Self-like JOIN – Students in the same department as a specific student (ID=1)
SELECT
    s2.student_id,
    s2.name        AS classmate_name,
    d.dept_name
FROM students s1
INNER JOIN students s2     ON s1.dept_id = s2.dept_id
INNER JOIN departments d   ON s1.dept_id = d.dept_id
WHERE s1.student_id = 1
  AND s2.student_id <> 1;

-- A8. 4-table JOIN – Full placement summary
SELECT
    s.name             AS student_name,
    d.dept_name,
    c.company_name,
    pr.position,
    pr.salary,
    pr.status          AS offer_status,
    sa.cgpa
FROM placement_results pr
INNER JOIN students          s  ON pr.student_id = s.student_id
INNER JOIN departments       d  ON s.dept_id     = d.dept_id
INNER JOIN companies         c  ON pr.company_id = c.company_id
INNER JOIN student_academics sa ON s.student_id  = sa.student_id
ORDER BY pr.salary DESC;

-- =========================================
-- SECTION B: SUBQUERIES
-- =========================================

-- B1. Simple Subquery – Students with CGPA above the overall average
SELECT
    s.student_id,
    s.name,
    sa.cgpa
FROM students s
JOIN student_academics sa ON s.student_id = sa.student_id
WHERE sa.cgpa > (SELECT AVG(cgpa) FROM student_academics)
ORDER BY sa.cgpa DESC;

-- B2. Nested Subquery – Companies requiring a skill that the student (ID=1) has
SELECT company_name
FROM companies
WHERE company_id IN (
    SELECT company_id
    FROM company_skills
    WHERE skill_id IN (
        SELECT skill_id
        FROM student_skills
        WHERE student_id = 1
    )
);

-- B3. Correlated Subquery – For each student, find if their CGPA is above
-- the average CGPA of their own department
SELECT
    s.student_id,
    s.name,
    sa.cgpa,
    d.dept_name
FROM students s
JOIN student_academics sa ON s.student_id = sa.student_id
JOIN departments d         ON s.dept_id   = d.dept_id
WHERE sa.cgpa > (
    SELECT AVG(sa2.cgpa)
    FROM students s2
    JOIN student_academics sa2 ON s2.student_id = sa2.student_id
    WHERE s2.dept_id = s.dept_id          -- ← correlated: references outer query
)
ORDER BY d.dept_name, sa.cgpa DESC;

-- B4. Correlated Subquery – Find students who scored the highest
-- in each skill test within their department
SELECT
    s.name        AS student_name,
    d.dept_name,
    sk.skill_name,
    str.score
FROM student_test_results str
JOIN students    s  ON str.student_id = s.student_id
JOIN departments d  ON s.dept_id      = d.dept_id
JOIN skill_tests st ON str.test_id    = st.test_id
JOIN skills      sk ON st.skill_id    = sk.skill_id
WHERE str.score = (
    SELECT MAX(str2.score)
    FROM student_test_results str2
    JOIN students s2 ON str2.student_id = s2.student_id
    WHERE s2.dept_id = s.dept_id          -- ← correlated
      AND str2.test_id = str.test_id
);

-- B5. Subquery in FROM (Derived Table) – Average salary by department
SELECT
    dept_name,
    ROUND(AVG(salary), 2) AS dept_avg_salary
FROM (
    SELECT
        d.dept_name,
        pr.salary
    FROM placement_results pr
    JOIN students    s ON pr.student_id = s.student_id
    JOIN departments d ON s.dept_id     = d.dept_id
    WHERE pr.status = 'accepted'
) AS dept_placements
GROUP BY dept_name
ORDER BY dept_avg_salary DESC;

-- B6. EXISTS Subquery – Students who have AT LEAST ONE skill test attempt
SELECT
    s.student_id,
    s.name,
    s.email
FROM students s
WHERE EXISTS (
    SELECT 1
    FROM student_test_results str
    WHERE str.student_id = s.student_id
);

-- B7. NOT EXISTS Subquery – Students who have NEVER applied for any placement
SELECT
    s.student_id,
    s.name,
    sa.cgpa
FROM students s
JOIN student_academics sa ON s.student_id = sa.student_id
WHERE NOT EXISTS (
    SELECT 1
    FROM placement_status ps
    WHERE ps.student_id = s.student_id
)
ORDER BY sa.cgpa DESC;

-- B8. Subquery with IN – Students placed in a Tech-industry company
SELECT
    s.name,
    sa.cgpa
FROM students s
JOIN student_academics sa ON s.student_id = sa.student_id
WHERE s.student_id IN (
    SELECT pr.student_id
    FROM placement_results pr
    JOIN companies c ON pr.company_id = c.company_id
    WHERE c.industry = 'Technology'
      AND pr.status  = 'accepted'
);

-- =========================================
-- SECTION C: VIEWS
-- =========================================

-- C1. View: Eligible Students – Students who meet min CGPA of any company
CREATE OR REPLACE VIEW vw_eligible_students AS
SELECT DISTINCT
    s.student_id,
    s.name,
    s.email,
    d.dept_name,
    sa.cgpa,
    sa.backlogs
FROM students s
JOIN departments     d  ON s.dept_id     = d.dept_id
JOIN student_academics sa ON s.student_id = sa.student_id
WHERE sa.cgpa >= (SELECT MIN(min_cgpa) FROM companies)
  AND sa.backlogs = 0;

-- C2. View: Full Placement Dashboard (simplifies complex 4-table join)
CREATE OR REPLACE VIEW vw_placement_dashboard AS
SELECT
    s.student_id,
    s.name             AS student_name,
    s.email,
    d.dept_name,
    sa.cgpa,
    c.company_name,
    c.industry,
    pr.position,
    pr.salary,
    pr.offer_date,
    pr.status          AS offer_status
FROM placement_results pr
JOIN students          s  ON pr.student_id = s.student_id
JOIN student_academics sa ON s.student_id  = sa.student_id
JOIN departments       d  ON s.dept_id     = d.dept_id
JOIN companies         c  ON pr.company_id = c.company_id;

-- C3. View: Company-wise Placement Stats (aggregate view)
CREATE OR REPLACE VIEW vw_company_stats AS
SELECT
    c.company_id,
    c.company_name,
    c.industry,
    c.min_cgpa         AS required_cgpa,
    COUNT(pr.result_id)       AS total_offers,
    SUM(CASE WHEN pr.status = 'accepted' THEN 1 ELSE 0 END) AS accepted,
    ROUND(AVG(pr.salary), 2)  AS avg_salary,
    MAX(pr.salary)             AS highest_salary
FROM companies c
LEFT JOIN placement_results pr ON c.company_id = pr.company_id
GROUP BY c.company_id, c.company_name, c.industry, c.min_cgpa;

-- C4. View: Student Skill Profile (security – hides sensitive columns)
CREATE OR REPLACE VIEW vw_student_skill_profile AS
SELECT
    s.student_id,
    s.name,
    d.dept_name,
    sk.skill_name,
    ss.proficiency,
    sk.category      AS skill_category
FROM student_skills ss
JOIN students    s  ON ss.student_id = s.student_id
JOIN skills      sk ON ss.skill_id   = sk.skill_id
JOIN departments d  ON s.dept_id     = d.dept_id;

-- C5. View: Unplaced Eligible Students (actionable business view)
CREATE OR REPLACE VIEW vw_unplaced_eligible AS
SELECT
    s.student_id,
    s.name,
    s.email,
    d.dept_name,
    sa.cgpa
FROM students s
JOIN departments     d  ON s.dept_id     = d.dept_id
JOIN student_academics sa ON s.student_id = sa.student_id
WHERE sa.backlogs = 0
  AND sa.cgpa >= 7.0
  AND s.student_id NOT IN (
      SELECT student_id FROM placement_results WHERE status = 'accepted'
  )
ORDER BY sa.cgpa DESC;

-- =========================================
-- SECTION D: USING THE VIEWS
-- =========================================

-- Query the eligible students view
SELECT * FROM vw_eligible_students ORDER BY cgpa DESC LIMIT 20;

-- Query placement dashboard filtered by company
SELECT * FROM vw_placement_dashboard WHERE company_name = 'Google';

-- Query company stats for top paying companies
SELECT * FROM vw_company_stats ORDER BY avg_salary DESC;

-- Query skill profile for a specific student
SELECT * FROM vw_student_skill_profile WHERE student_id = 1;

-- Query unplaced eligible students
SELECT * FROM vw_unplaced_eligible LIMIT 20;
