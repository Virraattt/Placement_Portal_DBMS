USE placement_system;

-- Q1: Students with CGPA > 8
SELECT student_id, name, cgpa
FROM students
WHERE cgpa > 8.0;

-- Q2: CGPA between 7 and 8.5
SELECT student_id, name, cgpa
FROM students
WHERE cgpa BETWEEN 7.0 AND 8.5;

-- Q3: Students from dept 1,2,3
SELECT student_id, name, dept_id
FROM students
WHERE dept_id IN (1, 2, 3);

-- Q4: Names starting with 'A'
SELECT student_id, name
FROM students
WHERE name LIKE 'A%';

-- Q5: Names ending with 'a'
SELECT student_id, name
FROM students
WHERE name LIKE '%a';

-- Q6: Names whose second letter is 'h'
SELECT student_id, name
FROM students
WHERE name LIKE '_h%';

-- Q7: Students without department
SELECT student_id, name
FROM students
WHERE dept_id IS NULL;

-- Q8: Students with department
SELECT student_id, name
FROM students
WHERE dept_id IS NOT NULL;

-- Q9: Sort students by CGPA desc
SELECT student_id, name, cgpa
FROM students
ORDER BY cgpa DESC;

-- Q10: Sort by dept_id asc, cgpa desc
SELECT student_id, name, dept_id, cgpa
FROM students
ORDER BY dept_id ASC, cgpa DESC;

-- Q11: Companies with min_cgpa ≥ 8 or name like '%Google%'
SELECT company_id, company_name, min_cgpa
FROM companies
WHERE min_cgpa >= 8.0
   OR company_name LIKE '%Google%';

-- Q12: Internships stipend > 10000 AND duration ≥ 6
SELECT internship_id, student_id, company_id, stipend, duration_months
FROM internships
WHERE stipend > 10000
  AND duration_months >= 6;

-- Q13: Students not in CSE (assume dept_id = 1 is CSE)
SELECT student_id, name, dept_id
FROM students
WHERE dept_id <> 1;

-- Q14: placement_offers with status Selected or Waiting
SELECT result_id, student_id, company_id, status
FROM placement_offers
WHERE status IN ('Selected', 'Waiting');

-- Q15: placement_status updated after 2025‑01‑01
SELECT *
FROM placement_status
WHERE updated_on > '2025-01-01';
