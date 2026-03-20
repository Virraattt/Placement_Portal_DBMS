USE placement_system;

-- Q1: Students with internships OR placement_offers
SELECT student_id FROM internships
UNION
SELECT student_id FROM placement_offers;

-- Q2: Same with duplicates
SELECT student_id FROM internships
UNION ALL
SELECT student_id FROM placement_offers;

-- Q3: Students with both internships and placement_offers
SELECT DISTINCT i.student_id
FROM internships i
JOIN placement_offers p ON i.student_id = p.student_id;

-- Q4: Students with internships but no placement offers
SELECT DISTINCT i.student_id
FROM internships i
LEFT JOIN placement_offers p
  ON i.student_id = p.student_id
WHERE p.student_id IS NULL;

-- Q5: Students with placement offers but no internships
SELECT DISTINCT p.student_id
FROM placement_offers p
LEFT JOIN internships i
  ON p.student_id = i.student_id
WHERE i.student_id IS NULL;

-- Q6: Student name with department name
SELECT s.student_id, s.name, d.dept_name
FROM students s
LEFT JOIN departments d ON s.dept_id = d.dept_id;

-- Q7: Student placements with company name
SELECT s.name AS student_name, c.company_name, p.status
FROM placement_offers p
JOIN students s  ON p.student_id = s.student_id
JOIN companies c ON p.company_id = c.company_id;

-- Q8: Internships with names
SELECT
    i.internship_id,
    s.name         AS student_name,
    c.company_name,
    i.duration_months,
    i.stipend
FROM internships i
JOIN students s  ON i.student_id = s.student_id
JOIN companies c ON i.company_id = c.company_id;

-- Q9: Student skills
SELECT
    s.student_id,
    s.name,
    sk.skill_name,
    ss.proficiency
FROM student_skills ss
JOIN students s ON ss.student_id = s.student_id
JOIN skills  sk ON ss.skill_id   = sk.skill_id;

-- Q10: All students & their skills (outer)
SELECT
    s.student_id,
    s.name,
    sk.skill_name,
    ss.proficiency
FROM students s
LEFT JOIN student_skills ss ON s.student_id = ss.student_id
LEFT JOIN skills sk         ON ss.skill_id = sk.skill_id;

-- Q11: Company skill requirements
SELECT
    c.company_name,
    sk.skill_name
FROM company_skills cs
JOIN companies c ON cs.company_id = c.company_id
JOIN skills   sk ON cs.skill_id   = sk.skill_id;

-- Q12: Students and their courses
SELECT
    s.name        AS student_name,
    c.course_name
FROM student_courses sc
JOIN students s ON sc.student_id = s.student_id
JOIN courses  c ON sc.course_id  = c.course_id;

-- Q13: Self join – student pairs in same dept
SELECT
    s1.student_id AS student1_id,
    s1.name       AS student1_name,
    s2.student_id AS student2_id,
    s2.name       AS student2_name,
    s1.dept_id
FROM students s1
JOIN students s2
  ON s1.dept_id = s2.dept_id
 AND s1.student_id < s2.student_id;

-- Q14: Departments with number of students
SELECT
    d.dept_id,
    d.dept_name,
    COUNT(s.student_id) AS student_count
FROM departments d
LEFT JOIN students s ON d.dept_id = s.dept_id
GROUP BY d.dept_id, d.dept_name;

-- Q15: Students and (hypothetical) usernames
SELECT
    s.student_id,
    s.name,
    u.username
FROM students s
LEFT JOIN users u
  ON u.username = CONCAT('stu', s.student_id);
