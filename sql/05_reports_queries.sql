-- =========================================
-- 05_reports_queries.sql
-- COMBINED REPORTING QUERIES FOR REVIEW DEMO
-- 21CSC205P Database Management Systems - Review 2
-- =========================================

USE placement_system;

-- =========================================
-- QUICK DEMO SEQUENCE (run these during review)
-- =========================================

-- DEMO 1: Show constraint violations are blocked
-- (Uncomment to test – will raise error due to CHECK constraint on cgpa)
-- INSERT INTO student_academics (student_id, cgpa) VALUES (999, 11.0);

-- DEMO 2: Aggregate functions at a glance
SELECT
    COUNT(*)                             AS total_students,
    ROUND(AVG(cgpa), 2)                  AS avg_cgpa,
    MAX(cgpa)                            AS best_cgpa,
    MIN(cgpa)                            AS lowest_cgpa,
    SUM(CASE WHEN backlogs > 0 THEN 1 ELSE 0 END) AS students_with_backlogs
FROM student_academics;

-- DEMO 3: GROUP BY + HAVING (departments with avg CGPA > 7.5)
SELECT
    d.dept_name,
    COUNT(s.student_id)         AS students,
    ROUND(AVG(sa.cgpa), 2)      AS avg_cgpa,
    MAX(sa.cgpa)                AS top_cgpa
FROM departments d
JOIN students          s  ON d.dept_id    = s.dept_id
JOIN student_academics sa ON s.student_id = sa.student_id
GROUP BY d.dept_id, d.dept_name
HAVING AVG(sa.cgpa) > 7.5
ORDER BY avg_cgpa DESC;

-- DEMO 4: SET OPERATION – UNION
SELECT student_id, name, 'Top Performer' AS category
FROM students
WHERE student_id IN (SELECT student_id FROM student_academics WHERE cgpa >= 9.0)
UNION
SELECT student_id, name, 'Placed'
FROM students
WHERE student_id IN (SELECT student_id FROM placement_results WHERE status = 'accepted')
ORDER BY category, student_id;

-- DEMO 5: Complex JOIN query (Criterion 2)
SELECT
    s.name                AS student_name,
    d.dept_name,
    sa.cgpa,
    c.company_name,
    pr.position,
    pr.salary,
    pr.status
FROM placement_results pr
INNER JOIN students          s  ON pr.student_id = s.student_id
INNER JOIN departments       d  ON s.dept_id     = d.dept_id
INNER JOIN companies         c  ON pr.company_id = c.company_id
INNER JOIN student_academics sa ON s.student_id  = sa.student_id
ORDER BY pr.salary DESC;

-- DEMO 6: Correlated subquery (Criterion 2)
SELECT s.name, sa.cgpa, d.dept_name, 'Above Dept Avg' AS remark
FROM students s
JOIN student_academics sa ON s.student_id = sa.student_id
JOIN departments d         ON s.dept_id   = d.dept_id
WHERE sa.cgpa > (
    SELECT AVG(sa2.cgpa)
    FROM student_academics sa2
    JOIN students s2 ON sa2.student_id = s2.student_id
    WHERE s2.dept_id = s.dept_id
)
ORDER BY d.dept_name, sa.cgpa DESC;

-- DEMO 7: Use the views (Criterion 2)
SELECT * FROM vw_placement_dashboard ORDER BY salary DESC LIMIT 10;
SELECT * FROM vw_company_stats       ORDER BY total_offers DESC;
SELECT * FROM vw_unplaced_eligible   LIMIT 10;

-- DEMO 8: Call stored function (Criterion 3)
SELECT
    s.student_id,
    s.name,
    sa.cgpa,
    fn_get_eligibility(s.student_id) AS placement_category
FROM students s
JOIN student_academics sa ON s.student_id = sa.student_id
ORDER BY sa.cgpa DESC;

-- DEMO 9: Call stored procedures (Criterion 3)
CALL sp_dept_placement_report();

-- DEMO 10: Trigger audit log
SELECT * FROM placement_audit_log ORDER BY changed_at DESC;
