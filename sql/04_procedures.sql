-- =========================================
-- CRITERION 3: FUNCTIONS, TRIGGERS, CURSORS
--              & EXCEPTION HANDLING (PL/SQL)
-- 21CSC205P Database Management Systems - Review 2
-- Placement Portal Project
-- =========================================

USE placement_system;

-- =========================================
-- SECTION A: STORED FUNCTIONS
-- =========================================

DROP FUNCTION IF EXISTS fn_get_eligibility;
DELIMITER //
-- A1. FUNCTION: Determine placement eligibility label for a student
CREATE FUNCTION fn_get_eligibility(p_student_id INT)
RETURNS VARCHAR(30)
DETERMINISTIC
READS SQL DATA
BEGIN
    DECLARE v_cgpa      DECIMAL(4,2);
    DECLARE v_backlogs  INT;
    DECLARE v_result    VARCHAR(30);

    -- Fetch CGPA and backlogs
    SELECT cgpa, backlogs
    INTO v_cgpa, v_backlogs
    FROM student_academics
    WHERE student_id = p_student_id
    LIMIT 1;

    -- Exception: no record found
    IF v_cgpa IS NULL THEN
        RETURN 'No Academic Record';
    END IF;

    IF v_backlogs > 0 THEN
        SET v_result = 'Not Eligible (Backlogs)';
    ELSEIF v_cgpa >= 8.5 THEN
        SET v_result = 'Eligible - Dream Companies';
    ELSEIF v_cgpa >= 7.5 THEN
        SET v_result = 'Eligible - Core Companies';
    ELSEIF v_cgpa >= 6.0 THEN
        SET v_result = 'Eligible - Mass Recruiters';
    ELSE
        SET v_result = 'Not Eligible (Low CGPA)';
    END IF;

    RETURN v_result;
END //
DELIMITER ;

-- Test the function
SELECT
    s.student_id,
    s.name,
    sa.cgpa,
    fn_get_eligibility(s.student_id) AS eligibility_status
FROM students s
JOIN student_academics sa ON s.student_id = sa.student_id
ORDER BY sa.cgpa DESC;


DROP FUNCTION IF EXISTS fn_placement_rate;
DELIMITER //
-- A2. FUNCTION: Calculate placement rate (%) for a given department
CREATE FUNCTION fn_placement_rate(p_dept_id INT)
RETURNS DECIMAL(5,2)
DETERMINISTIC
READS SQL DATA
BEGIN
    DECLARE v_total    INT DEFAULT 0;
    DECLARE v_placed   INT DEFAULT 0;
    DECLARE v_rate     DECIMAL(5,2) DEFAULT 0.00;

    SELECT COUNT(*) INTO v_total
    FROM students
    WHERE dept_id = p_dept_id;

    SELECT COUNT(DISTINCT pr.student_id) INTO v_placed
    FROM placement_results pr
    JOIN students s ON pr.student_id = s.student_id
    WHERE s.dept_id = p_dept_id
      AND pr.status = 'accepted';

    IF v_total = 0 THEN
        RETURN 0.00;
    END IF;

    SET v_rate = (v_placed / v_total) * 100;
    RETURN ROUND(v_rate, 2);
END //
DELIMITER ;

-- Test placement rate per department
SELECT
    dept_id,
    dept_name,
    fn_placement_rate(dept_id) AS placement_rate_pct
FROM departments
ORDER BY placement_rate_pct DESC;


-- =========================================
-- SECTION B: STORED PROCEDURES
-- =========================================

DROP PROCEDURE IF EXISTS sp_place_student;
DELIMITER //
-- B1. PROCEDURE: Record a placement offer with full exception handling
CREATE PROCEDURE sp_place_student(
    IN  p_student_id  INT,
    IN  p_company_id  INT,
    IN  p_position    VARCHAR(100),
    IN  p_salary      DECIMAL(12,2),
    IN  p_offer_date  DATE,
    OUT p_message     VARCHAR(200)
)
BEGIN
    DECLARE v_student_exists INT DEFAULT 0;
    DECLARE v_company_exists INT DEFAULT 0;
    DECLARE v_min_cgpa       DECIMAL(4,2);
    DECLARE v_student_cgpa   DECIMAL(4,2);
    DECLARE v_backlogs       INT;
    DECLARE EXIT HANDLER FOR SQLEXCEPTION
    BEGIN
        ROLLBACK;
        SET p_message = 'ERROR: Database exception occurred. Transaction rolled back.';
    END;

    START TRANSACTION;

    -- Validate student
    SELECT COUNT(*) INTO v_student_exists FROM students WHERE student_id = p_student_id;
    IF v_student_exists = 0 THEN
        SET p_message = 'ERROR: Student not found.';
        ROLLBACK;
        LEAVE sp_place_student;         -- named label exit
    END IF;

    -- Validate company
    SELECT COUNT(*) INTO v_company_exists FROM companies WHERE company_id = p_company_id;
    IF v_company_exists = 0 THEN
        SET p_message = 'ERROR: Company not found.';
        ROLLBACK;
        LEAVE sp_place_student;
    END IF;

    -- Fetch eligibility data
    SELECT sa.cgpa, sa.backlogs, c.min_cgpa
    INTO v_student_cgpa, v_backlogs, v_min_cgpa
    FROM student_academics sa, companies c
    WHERE sa.student_id = p_student_id
      AND c.company_id  = p_company_id;

    -- Check backlogs
    IF v_backlogs > 0 THEN
        SET p_message = CONCAT('ERROR: Student has ', v_backlogs, ' active backlogs.');
        ROLLBACK;
        LEAVE sp_place_student;
    END IF;

    -- Check CGPA eligibility
    IF v_student_cgpa < v_min_cgpa THEN
        SET p_message = CONCAT('ERROR: Student CGPA (', v_student_cgpa,
                               ') is below the company minimum (', v_min_cgpa, ').');
        ROLLBACK;
        LEAVE sp_place_student;
    END IF;

    -- Insert placement result
    INSERT INTO placement_results
        (student_id, company_id, position, salary, offer_date, status)
    VALUES
        (p_student_id, p_company_id, p_position, p_salary, p_offer_date, 'pending');

    -- Update placement status
    INSERT INTO placement_status
        (student_id, company_id, current_status)
    VALUES
        (p_student_id, p_company_id, 'offer')
    ON DUPLICATE KEY UPDATE current_status = 'offer', updated_at = NOW();

    COMMIT;
    SET p_message = CONCAT('SUCCESS: Placement recorded for student ', p_student_id,
                           ' at company ', p_company_id, '.');
END //
DELIMITER ;

-- Test the procedure
SET @msg = '';
CALL sp_place_student(1, 1, 'Software Engineer', 900000.00, '2025-06-01', @msg);
SELECT @msg AS result_message;


DROP PROCEDURE IF EXISTS sp_dept_placement_report;
DELIMITER //
-- B2. PROCEDURE: Generate department-wise placement report
CREATE PROCEDURE sp_dept_placement_report()
BEGIN
    SELECT
        d.dept_name                                                  AS Department,
        COUNT(DISTINCT s.student_id)                                 AS Total_Students,
        COUNT(DISTINCT pr.student_id)                                AS Placed_Students,
        ROUND(COUNT(DISTINCT pr.student_id) /
              COUNT(DISTINCT s.student_id)  * 100, 2)               AS Placement_Pct,
        ROUND(AVG(sa.cgpa), 2)                                       AS Avg_CGPA,
        ROUND(AVG(CASE WHEN pr.status='accepted' THEN pr.salary END), 2) AS Avg_Salary
    FROM departments d
    LEFT JOIN students          s  ON d.dept_id     = s.dept_id
    LEFT JOIN student_academics sa ON s.student_id  = sa.student_id
    LEFT JOIN placement_results pr ON s.student_id  = pr.student_id
    GROUP BY d.dept_id, d.dept_name
    ORDER BY Placement_Pct DESC;
END //
DELIMITER ;

CALL sp_dept_placement_report();


-- =========================================
-- SECTION C: CURSORS
-- =========================================

DROP PROCEDURE IF EXISTS sp_notify_eligible_students;
DELIMITER //
-- C1. CURSOR: Iterate over eligible students and log them for notification
CREATE PROCEDURE sp_notify_eligible_students(IN p_company_id INT)
BEGIN
    DECLARE v_done        INT DEFAULT FALSE;
    DECLARE v_student_id  INT;
    DECLARE v_name        VARCHAR(100);
    DECLARE v_email       VARCHAR(100);
    DECLARE v_cgpa        DECIMAL(4,2);
    DECLARE v_min_cgpa    DECIMAL(4,2);
    DECLARE v_count       INT DEFAULT 0;

    -- Cursor: eligible students for this company
    DECLARE cur_eligible CURSOR FOR
        SELECT s.student_id, s.name, s.email, sa.cgpa
        FROM students s
        JOIN student_academics sa ON s.student_id = sa.student_id
        WHERE sa.cgpa >= (SELECT min_cgpa FROM companies WHERE company_id = p_company_id)
          AND sa.backlogs = 0
          AND s.student_id NOT IN (
              SELECT student_id FROM placement_results
              WHERE company_id = p_company_id
          )
        ORDER BY sa.cgpa DESC;

    DECLARE CONTINUE HANDLER FOR NOT FOUND SET v_done = TRUE;

    -- Temporary log table for this run
    CREATE TEMPORARY TABLE IF NOT EXISTS tmp_eligible_log (
        student_id INT,
        student_name VARCHAR(100),
        email        VARCHAR(100),
        cgpa         DECIMAL(4,2),
        notified_at  TIMESTAMP DEFAULT CURRENT_TIMESTAMP
    );

    OPEN cur_eligible;

    read_loop: LOOP
        FETCH cur_eligible INTO v_student_id, v_name, v_email, v_cgpa;

        IF v_done THEN
            LEAVE read_loop;
        END IF;

        -- Insert into log (simulates sending notification)
        INSERT INTO tmp_eligible_log (student_id, student_name, email, cgpa)
        VALUES (v_student_id, v_name, v_email, v_cgpa);

        SET v_count = v_count + 1;
    END LOOP;

    CLOSE cur_eligible;

    -- Return the logged list and summary
    SELECT * FROM tmp_eligible_log ORDER BY cgpa DESC;
    SELECT v_count AS total_eligible_notified;

    DROP TEMPORARY TABLE tmp_eligible_log;
END //
DELIMITER ;

-- Test cursor-based procedure (company_id = 1 → Google, min_cgpa = 8.5)
CALL sp_notify_eligible_students(1);


-- =========================================
-- SECTION D: TRIGGERS
-- =========================================

DROP TRIGGER IF EXISTS trg_before_insert_placement;
DELIMITER //
-- D1. BEFORE INSERT Trigger – Prevent placement if backlogs > 0
CREATE TRIGGER trg_before_insert_placement
BEFORE INSERT ON placement_results
FOR EACH ROW
BEGIN
    DECLARE v_backlogs INT DEFAULT 0;

    SELECT backlogs INTO v_backlogs
    FROM student_academics
    WHERE student_id = NEW.student_id;

    IF v_backlogs > 0 THEN
        SIGNAL SQLSTATE '45000'
        SET MESSAGE_TEXT = 'Placement blocked: Student has active backlogs.';
    END IF;
END //
DELIMITER ;


DROP TRIGGER IF EXISTS trg_after_insert_placement;
DELIMITER //
-- D2. AFTER INSERT Trigger – Automatically update placement_status after a result is added
CREATE TRIGGER trg_after_insert_placement
AFTER INSERT ON placement_results
FOR EACH ROW
BEGIN
    -- If a placement result is inserted, create/update the placement_status row
    INSERT INTO placement_status (student_id, company_id, current_status)
    VALUES (NEW.student_id, NEW.company_id, 'offer')
    ON DUPLICATE KEY UPDATE
        current_status = 'offer',
        updated_at     = NOW();
END //
DELIMITER ;


DROP TRIGGER IF EXISTS trg_after_update_placement;
DELIMITER //
-- D3. AFTER UPDATE Trigger – Log whenever placement status changes to 'accepted'
CREATE TABLE IF NOT EXISTS placement_audit_log (
    audit_id    INT AUTO_INCREMENT PRIMARY KEY,
    student_id  INT,
    company_id  INT,
    old_status  VARCHAR(20),
    new_status  VARCHAR(20),
    changed_at  TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE TRIGGER trg_after_update_placement
AFTER UPDATE ON placement_results
FOR EACH ROW
BEGIN
    IF OLD.status <> NEW.status THEN
        INSERT INTO placement_audit_log
            (student_id, company_id, old_status, new_status)
        VALUES
            (NEW.student_id, NEW.company_id, OLD.status, NEW.status);
    END IF;
END //
DELIMITER ;

-- D4. BEFORE INSERT Trigger – Auto-assign passout_year if not provided
DROP TRIGGER IF EXISTS trg_before_insert_student;
DELIMITER //
CREATE TRIGGER trg_before_insert_student
BEFORE INSERT ON students
FOR EACH ROW
BEGIN
    IF NEW.passout_year IS NULL THEN
        SET NEW.passout_year = YEAR(CURDATE()) + 1;
    END IF;
END //
DELIMITER ;


-- =========================================
-- SECTION E: EXCEPTION HANDLING (Standalone)
-- =========================================

DROP PROCEDURE IF EXISTS sp_safe_skill_enroll;
DELIMITER //
-- E1. PROCEDURE: Enroll a student in a skill test with full exception handling
CREATE PROCEDURE sp_safe_skill_enroll(
    IN  p_student_id INT,
    IN  p_test_id    INT,
    IN  p_score      DECIMAL(6,2),
    OUT p_status     VARCHAR(200)
)
BEGIN
    DECLARE v_total_marks  INT;
    DECLARE v_already_done INT DEFAULT 0;

    -- Handler for duplicate entry (already enrolled)
    DECLARE CONTINUE HANDLER FOR 1062
    BEGIN
        SET p_status = 'WARNING: Student already has a result for this test. Use UPDATE instead.';
    END;

    -- Handler for any general SQL exception
    DECLARE EXIT HANDLER FOR SQLEXCEPTION
    BEGIN
        ROLLBACK;
        SET p_status = 'ERROR: An unexpected database error occurred.';
    END;

    START TRANSACTION;

    -- Validate test exists
    SELECT total_marks INTO v_total_marks
    FROM skill_tests WHERE test_id = p_test_id;

    IF v_total_marks IS NULL THEN
        SET p_status = 'ERROR: Skill test not found.';
        ROLLBACK;
        LEAVE sp_safe_skill_enroll;
    END IF;

    -- Validate score range
    IF p_score < 0 OR p_score > v_total_marks THEN
        SET p_status = CONCAT('ERROR: Score must be between 0 and ', v_total_marks, '.');
        ROLLBACK;
        LEAVE sp_safe_skill_enroll;
    END IF;

    -- Insert result
    INSERT INTO student_test_results (student_id, test_id, score)
    VALUES (p_student_id, p_test_id, p_score);

    COMMIT;
    SET p_status = CONCAT('SUCCESS: Score ', p_score, '/', v_total_marks,
                          ' recorded for student ', p_student_id, '.');
END //
DELIMITER ;

-- Test exception handling procedure
SET @status_out = '';
CALL sp_safe_skill_enroll(1, 1, 85.00, @status_out);
SELECT @status_out AS result;

-- Test with invalid score (should trigger error)
CALL sp_safe_skill_enroll(1, 1, 999.00, @status_out);
SELECT @status_out AS result;


DROP PROCEDURE IF EXISTS sp_batch_placement_update;
DELIMITER //
-- E2. PROCEDURE: Batch update placement status with transaction + exception handling
CREATE PROCEDURE sp_batch_placement_update(
    IN  p_company_id   INT,
    IN  p_new_status   VARCHAR(20),
    OUT p_rows_updated INT
)
BEGIN
    DECLARE EXIT HANDLER FOR SQLEXCEPTION
    BEGIN
        ROLLBACK;
        SET p_rows_updated = -1;   -- Error sentinel value
    END;

    -- Validate status value
    IF p_new_status NOT IN ('pending','accepted','rejected','joined') THEN
        SIGNAL SQLSTATE '45000'
        SET MESSAGE_TEXT = 'Invalid status value provided.';
    END IF;

    START TRANSACTION;

    UPDATE placement_results
    SET status = p_new_status
    WHERE company_id = p_company_id
      AND status     = 'pending';

    SET p_rows_updated = ROW_COUNT();

    COMMIT;
END //
DELIMITER ;

-- Test batch update
SET @rows = 0;
CALL sp_batch_placement_update(2, 'accepted', @rows);
SELECT @rows AS rows_updated;

-- =========================================
-- VERIFY TRIGGERS AND AUDIT LOG
-- =========================================

-- Check the audit log after any status updates
SELECT * FROM placement_audit_log ORDER BY changed_at DESC LIMIT 10;
