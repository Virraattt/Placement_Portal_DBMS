-- ---------------------------------------------------------
-- Phase 4: Alumni Tracking Module
-- ---------------------------------------------------------
USE placement_system;

-- 1. Create the base Alumni Table
CREATE TABLE IF NOT EXISTS alumni (
    alumni_id INT AUTO_INCREMENT PRIMARY KEY,
    student_id INT UNIQUE NOT NULL,
    graduation_year INT NOT NULL,
    linkedin_url VARCHAR(255),
    current_status VARCHAR(50) DEFAULT 'Employed', -- Employed, Higher Education, etc.
    FOREIGN KEY (student_id) REFERENCES students(student_id) ON DELETE CASCADE
);

-- 2. Create Temporal Career History Table (For tracking career progression)
CREATE TABLE IF NOT EXISTS alumni_career_history (
    history_id INT AUTO_INCREMENT PRIMARY KEY,
    alumni_id INT NOT NULL,
    company_name VARCHAR(100) NOT NULL,
    role_title VARCHAR(100) NOT NULL,
    salary_lpa DECIMAL(10, 2),
    start_date DATE NOT NULL,
    end_date DATE NULL, -- NULL implies this is the current job
    is_current BOOLEAN DEFAULT FALSE,
    FOREIGN KEY (alumni_id) REFERENCES alumni(alumni_id) ON DELETE CASCADE
);

-- 3. Trigger to ensure only one "Current" job per alumni
DELIMITER //
DROP TRIGGER IF EXISTS trg_before_insert_career_history //
CREATE TRIGGER trg_before_insert_career_history
BEFORE INSERT ON alumni_career_history
FOR EACH ROW
BEGIN
    IF NEW.is_current = TRUE THEN
        -- Mark all other jobs for this alumni as not current and set their end date if null
        UPDATE alumni_career_history 
        SET is_current = FALSE, end_date = CURRENT_DATE()
        WHERE alumni_id = NEW.alumni_id AND is_current = TRUE;
    END IF;
END //
DELIMITER ;


-- ---------------------------------------------------------
-- Longitudinal Analytical Queries
-- ---------------------------------------------------------

-- View: Alumni Distribution Across Industries / Companies
CREATE OR REPLACE VIEW vw_alumni_company_distribution AS
SELECT 
    company_name, 
    COUNT(alumni_id) as alumni_count
FROM alumni_career_history
WHERE is_current = TRUE
GROUP BY company_name
ORDER BY alumni_count DESC;

-- Query: Average Salary Growth Tracking (First Job vs Current Job)
/*
WITH FirstJob AS (
    SELECT alumni_id, salary_lpa as starting_salary 
    FROM (
        SELECT alumni_id, salary_lpa, ROW_NUMBER() OVER(PARTITION BY alumni_id ORDER BY start_date ASC) as rn
        FROM alumni_career_history
    ) t WHERE rn = 1
),
CurrentJob AS (
    SELECT alumni_id, salary_lpa as current_salary 
    FROM alumni_career_history 
    WHERE is_current = TRUE
)
SELECT 
    f.alumni_id, 
    s.name,
    f.starting_salary, 
    c.current_salary,
    -- Formula: ((Current - Start) / Start) * 100
    ROUND(((c.current_salary - f.starting_salary) / f.starting_salary) * 100, 2) AS growth_percentage
FROM FirstJob f
JOIN CurrentJob c ON f.alumni_id = c.alumni_id
JOIN alumni a ON f.alumni_id = a.alumni_id
JOIN students s ON a.student_id = s.student_id
WHERE c.current_salary > f.starting_salary;
*/
