USE placement_system;

-- Q1: Total students
SELECT COUNT(*) AS total_students
FROM students;

-- Q2: Distinct departments with students
SELECT COUNT(DISTINCT dept_id) AS dept_count_with_students
FROM students;

-- Q3: Average CGPA
SELECT AVG(cgpa) AS avg_cgpa
FROM students;

-- Q4: Max/min/avg CGPA per dept
SELECT
    dept_id,
    COUNT(*)  AS student_count,
    MAX(cgpa) AS max_cgpa,
    MIN(cgpa) AS min_cgpa,
    AVG(cgpa) AS avg_cgpa
FROM students
GROUP BY dept_id;

-- Q5: Departments with >2 students
SELECT
    dept_id,
    COUNT(*) AS student_count
FROM students
GROUP BY dept_id
HAVING COUNT(*) > 2;

-- Q6: Internships per company
SELECT
    company_id,
    COUNT(*) AS internship_count
FROM internships
GROUP BY company_id;

-- Q7: Total stipend by company
SELECT
    company_id,
    SUM(stipend) AS total_stipend
FROM internships
GROUP BY company_id;

-- Q8: Placement_status counts per status
SELECT
    status,
    COUNT(*) AS student_count
FROM placement_status
GROUP BY status;

-- Q9: Average/max/min marks per test
SELECT
    test_id,
    AVG(marks_scored) AS avg_marks,
    MAX(marks_scored) AS max_marks,
    MIN(marks_scored) AS min_marks
FROM student_test_results
GROUP BY test_id;

-- Q10: Students per skill
SELECT
    skill_id,
    COUNT(*) AS student_count
FROM student_skills
GROUP BY skill_id;

-- Q11: Average proficiency ≥ 3
SELECT
    skill_id,
    AVG(proficiency) AS avg_proficiency
FROM student_skills
GROUP BY skill_id
HAVING AVG(proficiency) >= 3;

-- Q12: Login count per user
SELECT
    user_id,
    COUNT(*) AS login_count
FROM login_logs
GROUP BY user_id;

-- Q13: Selected students per company
SELECT
    company_id,
    COUNT(*) AS selected_count
FROM placement_offers
WHERE status = 'Selected'
GROUP BY company_id;

-- Q14: Department with highest average CGPA
SELECT dept_id, avg_cgpa
FROM (
    SELECT dept_id, AVG(cgpa) AS avg_cgpa
    FROM students
    GROUP BY dept_id
) AS t
ORDER BY avg_cgpa DESC
LIMIT 1;

-- Q15: Test count per skill in skill_tests
SELECT
    skill_id,
    COUNT(*) AS test_count
FROM skill_tests
GROUP BY skill_id;
