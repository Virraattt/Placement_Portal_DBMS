USE placement_system;

-- Q1: Students with CGPA > CGPA of student_id 1
SELECT student_id, name, cgpa
FROM students
WHERE cgpa > (
    SELECT cgpa FROM students WHERE student_id = 1
);

-- Q2: Students in same dept as 'Arun Kumar'
SELECT student_id, name, dept_id
FROM students
WHERE dept_id = (
    SELECT dept_id FROM students WHERE name = 'Arun Kumar'
);

-- Q3: Students with minimum CGPA
SELECT student_id, name, cgpa
FROM students
WHERE cgpa = (SELECT MIN(cgpa) FROM students);

-- Q4: Companies with min_cgpa > avg student CGPA
SELECT company_id, company_name, min_cgpa
FROM companies
WHERE min_cgpa > (SELECT AVG(cgpa) FROM students);

-- Q5: Students having at least one placement offer
SELECT student_id, name
FROM students
WHERE student_id IN (
    SELECT DISTINCT student_id FROM placement_offers
);

-- Q6: Students who never did internship
SELECT student_id, name
FROM students
WHERE student_id NOT IN (
    SELECT DISTINCT student_id FROM internships
);

-- Q7: Students who know both SQL and Java
SELECT s.student_id, s.name
FROM students s
WHERE s.student_id IN (
    SELECT ss1.student_id
    FROM student_skills ss1
    JOIN skills sk1 ON ss1.skill_id = sk1.skill_id
    WHERE sk1.skill_name = 'SQL'
)
AND s.student_id IN (
    SELECT ss2.student_id
    FROM student_skills ss2
    JOIN skills sk2 ON ss2.skill_id = sk2.skill_id
    WHERE sk2.skill_name = 'Java'
);

-- Q8: Companies needing at least one skill that student 1 has
SELECT DISTINCT c.company_id, c.company_name
FROM companies c
WHERE c.company_id IN (
    SELECT cs.company_id
    FROM company_skills cs
    WHERE cs.skill_id IN (
        SELECT skill_id
        FROM student_skills
        WHERE student_id = 1
    )
);

-- Q9: Students whose CGPA > dept average CGPA
SELECT s.student_id, s.name, s.dept_id, s.cgpa
FROM students s
WHERE s.cgpa > (
    SELECT AVG(s2.cgpa)
    FROM students s2
    WHERE s2.dept_id = s.dept_id
);

-- Q10: Company with highest total stipend
SELECT c.company_id, c.company_name
FROM companies c
WHERE c.company_id = (
    SELECT company_id
    FROM internships
    GROUP BY company_id
    ORDER BY SUM(stipend) DESC
    LIMIT 1
);

-- Q11: Students having more skills than average skills per student
SELECT s.student_id, s.name
FROM students s
WHERE (
    SELECT COUNT(*)
    FROM student_skills ss
    WHERE ss.student_id = s.student_id
) > (
    SELECT AVG(skill_count)
    FROM (
        SELECT student_id, COUNT(*) AS skill_count
        FROM student_skills
        GROUP BY student_id
    ) AS t
);

-- Q12: Students whose highest test score ≥ 80
SELECT DISTINCT s.student_id, s.name
FROM students s
WHERE (
    SELECT MAX(r.marks_scored)
    FROM student_test_results r
    WHERE r.student_id = s.student_id
) >= 80;

-- Q13: Students whose total test marks > 200
SELECT s.student_id, s.name
FROM students s
WHERE (
    SELECT SUM(r.marks_scored)
    FROM student_test_results r
    WHERE r.student_id = s.student_id
) > 200;

-- Q14: Companies that have never selected anyone
SELECT c.company_id, c.company_name
FROM companies c
WHERE c.company_id NOT IN (
    SELECT DISTINCT company_id
    FROM placement_offers
    WHERE status = 'Selected'
);

-- Q15: Students placed in same companies as student 1
SELECT DISTINCT s.student_id, s.name
FROM students s
WHERE s.student_id IN (
    SELECT student_id
    FROM placement_offers
    WHERE company_id IN (
        SELECT company_id
        FROM placement_offers
        WHERE student_id = 1
    )
)
AND s.student_id <> 1;
