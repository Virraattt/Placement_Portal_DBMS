-- ---------------------------------------------------------
-- Phase 2: Automated Eligibility Engine
-- ---------------------------------------------------------
USE placement_system;

-- 1. Create the Eligibility Results Table
CREATE TABLE IF NOT EXISTS eligibility_results (
    company_id INT,
    student_id INT,
    eligibility_status VARCHAR(20) DEFAULT 'Eligible',
    calculated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    PRIMARY KEY (company_id, student_id),
    FOREIGN KEY (company_id) REFERENCES companies(company_id) ON DELETE CASCADE,
    FOREIGN KEY (student_id) REFERENCES students(student_id) ON DELETE CASCADE
);

-- 2. Stored Procedure to Calculate Eligibility for a Specific Company
DELIMITER //

DROP PROCEDURE IF EXISTS calculate_eligibility //

CREATE PROCEDURE calculate_eligibility(IN p_company_id INT)
BEGIN
    DECLARE v_min_cgpa FLOAT;
    DECLARE v_req_skill_count INT;
    
    -- Get company criteria
    SELECT min_cgpa INTO v_min_cgpa FROM companies WHERE company_id = p_company_id;
    
    -- Optional: If company specifies required skills in company_skills
    SELECT COUNT(*) INTO v_req_skill_count FROM company_skills WHERE company_id = p_company_id;

    -- Clear outdated eligibility for this company
    DELETE FROM eligibility_results WHERE company_id = p_company_id;

    -- Insert eligible students based strictly on academics & skills
    INSERT INTO eligibility_results (company_id, student_id)
    SELECT 
        c.company_id, 
        s.student_id
    FROM students s
    JOIN student_academics sa ON s.student_id = sa.student_id
    JOIN companies c ON c.company_id = p_company_id
    WHERE sa.cgpa >= c.min_cgpa
      -- Example criteria: ensure no heavy active backlogs
      AND (sa.active_backlogs IS NULL OR sa.active_backlogs = 0)
      -- Check Skills if company requires them
      AND (
          v_req_skill_count = 0 
          OR 
          (SELECT COUNT(DISTINCT skill_id) FROM student_skills WHERE student_id = s.student_id AND skill_id IN (SELECT skill_id FROM company_skills WHERE company_id = p_company_id)) >= v_req_skill_count
      );

END //

DELIMITER ;

-- 3. Triggers to maintain automatic updating
DELIMITER //

-- Trigger: When Company updates its min_cgpa or criteria
DROP TRIGGER IF EXISTS trg_after_company_update //
CREATE TRIGGER trg_after_company_update
AFTER UPDATE ON companies
FOR EACH ROW
BEGIN
    IF NEW.min_cgpa != OLD.min_cgpa THEN
        CALL calculate_eligibility(NEW.company_id);
    END IF;
END //

-- Trigger: When Student Academic records are updated
DROP TRIGGER IF EXISTS trg_after_student_academics_update //
CREATE TRIGGER trg_after_student_academics_update
AFTER UPDATE ON student_academics
FOR EACH ROW
BEGIN
    DECLARE done INT DEFAULT FALSE;
    DECLARE comp_id INT;
    DECLARE comp_cursor CURSOR FOR SELECT company_id FROM companies;
    DECLARE CONTINUE HANDLER FOR NOT FOUND SET done = TRUE;

    -- Re-evaluate this specific student against ALL companies
    -- Note: Calling calculating procedure for ALL companies is expensive. 
    -- For scale, we only recalculate what belongs to the student.
    
    OPEN comp_cursor;
    
    read_loop: LOOP
        FETCH comp_cursor INTO comp_id;
        IF done THEN
            LEAVE read_loop;
        END IF;

        -- Remove student from particular company eligibility if they no longer qualify
        DELETE FROM eligibility_results 
        WHERE student_id = NEW.student_id AND company_id = comp_id;
        
        -- Insert them if they qualify
        INSERT IGNORE INTO eligibility_results (company_id, student_id)
        SELECT comp_id, NEW.student_id
        FROM companies c
        WHERE c.company_id = comp_id 
          AND NEW.cgpa >= c.min_cgpa 
          AND (NEW.active_backlogs IS NULL OR NEW.active_backlogs = 0);
          
    END LOOP;
    
    CLOSE comp_cursor;
END //

DELIMITER ;

-- ---------------------------------------------------------
-- Example Test Queries for Eligibility Engine
-- ---------------------------------------------------------
/*
-- Run engine manually for company ID 1:
CALL calculate_eligibility(1);

-- View eligible students for company 1:
SELECT s.name, sa.cgpa, e.eligibility_status 
FROM eligibility_results e
JOIN students s ON e.student_id = s.student_id
JOIN student_academics sa ON s.student_id = sa.student_id
WHERE e.company_id = 1;
*/
