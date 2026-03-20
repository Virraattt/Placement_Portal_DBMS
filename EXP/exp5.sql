USE placement_system;

-- Q1: Case functions on student names
SELECT
    name,
    UPPER(name)   AS upper_name,
    LOWER(name)   AS lower_name,
    CONCAT(UCASE(LEFT(name,1)), LCASE(SUBSTRING(name,2))) AS initcap_name
FROM students;

-- Q2: Round/Truncate CGPA
SELECT
    student_id,
    name,
    cgpa,
    ROUND(cgpa, 1)      AS rounded_cgpa,
    TRUNCATE(cgpa, 1)   AS truncated_cgpa
FROM students;

-- Q3: Format internship stipend
SELECT
    internship_id,
    FORMAT(stipend, 0) AS stipend_formatted
FROM internships;

-- Q4: Length of company name
SELECT
    company_id,
    company_name,
    LENGTH(company_name) AS name_length
FROM companies;

-- Q5: Concatenate name and dept
SELECT
    student_id,
    CONCAT(name, ' (Dept ', IFNULL(dept_id, 'NA'), ')') AS student_dept
FROM students;

-- Q6: Replace 'Technology' with 'Tech'
SELECT
    company_name,
    REPLACE(company_name, 'Technology', 'Tech') AS short_name
FROM companies;

-- Q7: IFNULL on CGPA
SELECT
    student_id,
    name,
    IFNULL(cgpa, 0) AS safe_cgpa
FROM students;

-- Q8: CASE on CGPA
SELECT
    student_id,
    name,
    cgpa,
    CASE
        WHEN cgpa >= 9 THEN 'Excellent'
        WHEN cgpa >= 8 THEN 'Very Good'
        WHEN cgpa >= 7 THEN 'Good'
        ELSE 'Average'
    END AS cgpa_category
FROM students;

-- Q9: Date/time parts from login_logs
SELECT
    log_id,
    DATE(login_time)      AS login_date,
    TIME(login_time)      AS login_time_only,
    DAYNAME(login_time)   AS login_day,
    MONTHNAME(login_time) AS login_month
FROM login_logs;

-- Q10: Add 30 days to login_time
SELECT
    log_id,
    login_time,
    DATE_ADD(login_time, INTERVAL 30 DAY) AS after_30_days
FROM login_logs;

-- Q11: ABS difference from CGPA 8
SELECT
    student_id,
    name,
    ABS(cgpa - 8.0) AS diff_from_8
FROM students;

-- Q12: POWER and SQRT example
SELECT
    POW(2, 3) AS two_pow_three,
    SQRT(16)  AS sqrt_16;

-- Q13: SUBSTRING company_name
SELECT
    company_id,
    company_name,
    SUBSTRING(company_name, 1, 5) AS short_code
FROM companies;

-- Q14: ROUND(min_cgpa)
SELECT
    company_id,
    company_name,
    min_cgpa,
    ROUND(min_cgpa) AS rounded_min_cgpa
FROM companies;

-- Q15: Current date/time
SELECT
    CURRENT_DATE() AS today,
    CURRENT_TIME() AS now_time,
    NOW()          AS now_timestamp;
