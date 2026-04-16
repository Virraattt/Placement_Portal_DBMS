-- =========================================
-- DATABASE VERIFICATION QUERIES
-- Manual SQL queries to verify insert operations and data integrity
-- =========================================

-- USE YOUR DATABASE
-- USE placement_system_er;

-- =========================================
-- 1. STUDENT_DETAILS TABLE VERIFICATION
-- =========================================

-- Check total number of students
SELECT COUNT(*) as total_students FROM student_details;

-- Get latest 10 inserted students
SELECT * FROM student_details 
ORDER BY userid DESC 
LIMIT 10;

-- Verify specific student by ID (replace 123 with actual ID)
SELECT * FROM student_details WHERE userid = 123;

-- Check for duplicate emails
SELECT email, COUNT(*) as duplicate_count 
FROM student_details 
GROUP BY email 
HAVING COUNT(*) > 1;

-- Check for NULL values in required fields
SELECT 
    COUNT(*) as total,
    SUM(CASE WHEN name IS NULL THEN 1 ELSE 0 END) as null_names,
    SUM(CASE WHEN email IS NULL THEN 1 ELSE 0 END) as null_emails
FROM student_details;

-- =========================================
-- 2. STUDENT_ACADEMICS TABLE VERIFICATION
-- =========================================

-- Check total academic records
SELECT COUNT(*) as total_academic_records FROM student_academics;

-- Get latest 10 academic records
SELECT sa.*, sd.name as student_name, sd.email as student_email
FROM student_academics sa
JOIN student_details sd ON sa.userid = sd.userid
ORDER BY sa.userid DESC
LIMIT 10;

-- Verify academic record for specific student
SELECT sa.*, sd.name as student_name 
FROM student_academics sa
JOIN student_details sd ON sa.userid = sd.userid
WHERE sa.userid = 123;  -- Replace with actual student ID

-- Check CGPA distribution
SELECT 
    CASE 
        WHEN cgpa >= 9.0 THEN 'Excellent (9.0+)'
        WHEN cgpa >= 8.0 THEN 'Very Good (8.0-8.9)'
        WHEN cgpa >= 7.0 THEN 'Good (7.0-7.9)'
        WHEN cgpa >= 6.0 THEN 'Average (6.0-6.9)'
        ELSE 'Below Average (<6.0)'
    END as cgpa_category,
    COUNT(*) as student_count
FROM student_academics
WHERE cgpa IS NOT NULL
GROUP BY 
    CASE 
        WHEN cgpa >= 9.0 THEN 'Excellent (9.0+)'
        WHEN cgpa >= 8.0 THEN 'Very Good (8.0-8.9)'
        WHEN cgpa >= 7.0 THEN 'Good (7.0-7.9)'
        WHEN cgpa >= 6.0 THEN 'Average (6.0-6.9)'
        ELSE 'Below Average (<6.0)'
    END
ORDER BY MIN(cgpa) DESC;

-- =========================================
-- 3. COMPANY TABLE VERIFICATION
-- =========================================

-- Check total companies
SELECT COUNT(*) as total_companies FROM company;

-- Get latest 10 inserted companies
SELECT * FROM company 
ORDER BY company_id DESC 
LIMIT 10;

-- Verify specific company by ID
SELECT * FROM company WHERE company_id = 1;

-- Check companies by branch requirements
SELECT 
    branch,
    COUNT(*) as company_count,
    AVG(CASE WHEN cgpa IS NOT NULL THEN cgpa ELSE 0 END) as avg_required_cgpa
FROM company
WHERE branch IS NOT NULL
GROUP BY branch
ORDER BY company_count DESC;

-- =========================================
-- 4. FACULTY TABLE VERIFICATION
-- =========================================

-- Check total faculty members
SELECT COUNT(*) as total_faculty FROM faculty;

-- Get latest 10 faculty members
SELECT * FROM faculty 
ORDER BY staff_userid DESC 
LIMIT 10;

-- Verify faculty by role distribution
SELECT 
    role,
    COUNT(*) as faculty_count,
    COUNT(*) * 100.0 / (SELECT COUNT(*) FROM faculty) as percentage
FROM faculty
GROUP BY role
ORDER BY faculty_count DESC;

-- =========================================
-- 5. INSERT VERIFICATION QUERIES
-- =========================================

-- Verify recent inserts (last 1 hour)
SELECT 
    'student_details' as table_name,
    COUNT(*) as recent_inserts,
    MIN(userid) as min_id,
    MAX(userid) as max_id
FROM student_details
WHERE userid >= (
    SELECT MAX(userid) - 1000  -- Adjust based on your insert volume
    FROM student_details
);

-- Check insert patterns by hour
SELECT 
    HOUR(created_at) as insert_hour,
    COUNT(*) as insert_count
FROM student_details
WHERE DATE(created_at) = CURDATE()
GROUP BY HOUR(created_at)
ORDER BY insert_hour;

-- =========================================
-- 6. DATA INTEGRITY CHECKS
-- =========================================

-- Check orphaned academic records (students that don't exist)
SELECT COUNT(*) as orphaned_academics
FROM student_academics sa
LEFT JOIN student_details sd ON sa.userid = sd.userid
WHERE sd.userid IS NULL;

-- Check students without academic records
SELECT 
    COUNT(*) as students_without_academics
FROM student_details sd
LEFT JOIN student_academics sa ON sd.userid = sa.userid
WHERE sa.userid IS NULL;

-- Verify foreign key constraints
SELECT 
    TABLE_NAME,
    COLUMN_NAME,
    REFERENCED_TABLE_NAME,
    REFERENCED_COLUMN_NAME
FROM INFORMATION_SCHEMA.KEY_COLUMN_USAGE
WHERE TABLE_SCHEMA = 'placement_system_er'
  AND REFERENCED_TABLE_SCHEMA = 'placement_system_er'
  AND REFERENCED_TABLE_NAME IS NOT NULL;

-- =========================================
-- 7. PERFORMANCE ANALYSIS QUERIES
-- =========================================

-- Table sizes and row counts
SELECT 
    TABLE_NAME,
    ROUND(((DATA_LENGTH + INDEX_LENGTH) / 1024 / 1024), 2) as size_mb,
    TABLE_ROWS as estimated_rows
FROM INFORMATION_SCHEMA.TABLES
WHERE TABLE_SCHEMA = 'placement_system_er'
ORDER BY (DATA_LENGTH + INDEX_LENGTH) DESC;

-- Index usage analysis
SELECT 
    TABLE_NAME,
    INDEX_NAME,
    COLUMN_NAME,
    CARDINALITY,
    SUB_PART,
    NULLABLE
FROM INFORMATION_SCHEMA.STATISTICS
WHERE TABLE_SCHEMA = 'placement_system_er'
ORDER BY TABLE_NAME, INDEX_NAME;

-- =========================================
-- 8. RECENT ACTIVITY LOGS
-- =========================================

-- Recent student registrations (last 7 days)
SELECT 
    DATE(created_at) as registration_date,
    COUNT(*) as daily_registrations
FROM student_details
WHERE created_at >= DATE_SUB(CURDATE(), INTERVAL 7 DAY)
GROUP BY DATE(created_at)
ORDER BY registration_date DESC;

-- Most active branches (by student count)
SELECT 
    branch,
    COUNT(*) as student_count,
    ROUND(COUNT(*) * 100.0 / (SELECT COUNT(*) FROM student_details), 2) as percentage
FROM student_details
WHERE branch IS NOT NULL
GROUP BY branch
ORDER BY student_count DESC;

-- =========================================
-- 9. VERIFICATION SUMMARY REPORT
-- =========================================

-- Complete verification report
SELECT 
    'Student Details' as metric_type,
    (SELECT COUNT(*) FROM student_details) as total_records,
    (SELECT COUNT(*) FROM student_details WHERE DATE(created_at) = CURDATE()) as today_inserts,
    (SELECT COUNT(*) FROM student_details WHERE email IS NULL) as null_emails,
    (SELECT COUNT(*) FROM student_details WHERE name IS NULL) as null_names
UNION ALL
SELECT 
    'Student Academics' as metric_type,
    (SELECT COUNT(*) FROM student_academics) as total_records,
    (SELECT AVG(cgpa) FROM student_academics WHERE cgpa IS NOT NULL) as avg_cgpa,
    (SELECT COUNT(*) FROM student_academics WHERE backlogs > 0) as students_with_backlogs
UNION ALL
SELECT 
    'Companies' as metric_type,
    (SELECT COUNT(*) FROM company) as total_records,
    (SELECT COUNT(*) FROM company WHERE branch IS NOT NULL) as with_branch_specified,
    (SELECT AVG(CASE WHEN cgpa IS NOT NULL THEN cgpa ELSE 0 END) FROM company WHERE cgpa IS NOT NULL) as avg_required_cgpa
UNION ALL
SELECT 
    'Faculty' as metric_type,
    (SELECT COUNT(*) FROM faculty) as total_records,
    (SELECT COUNT(*) FROM faculty WHERE role = 'HOD') as hod_count,
    (SELECT COUNT(*) FROM faculty WHERE role = 'coordinator') as coordinator_count;

-- =========================================
-- 10. MANUAL VERIFICATION PROCEDURES
-- =========================================

-- Procedure to verify student insertion
DELIMITER //
CREATE PROCEDURE VerifyStudentInsert(IN student_id INT)
BEGIN
    DECLARE student_exists INT;
    
    -- Check if student exists
    SELECT COUNT(*) INTO student_exists 
    FROM student_details 
    WHERE userid = student_id;
    
    IF student_exists > 0 THEN
        SELECT 
            'SUCCESS' as status,
            CONCAT('Student ', student_id, ' verified and exists') as message;
    ELSE
        SELECT 
            'ERROR' as status,
            CONCAT('Student ', student_id, ' not found') as message;
    END IF;
END //
DELIMITER ;

-- Procedure to check data integrity
DELIMITER //
CREATE PROCEDURE CheckDataIntegrity()
BEGIN
    DECLARE orphaned_academics INT;
    DECLARE missing_academics INT;
    
    -- Check orphaned academic records
    SELECT COUNT(*) INTO orphaned_academics
    FROM student_academics sa
    LEFT JOIN student_details sd ON sa.userid = sd.userid
    WHERE sd.userid IS NULL;
    
    -- Check students without academics
    SELECT COUNT(*) INTO missing_academics
    FROM student_details sd
    LEFT JOIN student_academics sa ON sd.userid = sa.userid
    WHERE sa.userid IS NULL;
    
    SELECT 
        'Data Integrity Check' as check_type,
        CASE 
            WHEN orphaned_academics > 0 THEN 'WARNING'
            WHEN missing_academics > 0 THEN 'WARNING'
            ELSE 'PASS'
        END as status,
        CONCAT('Orphaned academics: ', orphaned_academics, ', Missing academics: ', missing_academics) as details;
END //
DELIMITER ;

-- =========================================
-- USAGE INSTRUCTIONS
-- =========================================

/*
To use these verification queries:

1. Connect to your MySQL database:
   mysql -u root -p placement_system_er

2. Run basic counts:
   source verification_queries.sql

3. Check specific tables:
   -- Students
   SELECT COUNT(*) FROM student_details;
   
   -- Latest records
   SELECT * FROM student_details ORDER BY userid DESC LIMIT 10;
   
4. Verify data integrity:
   CALL CheckDataIntegrity();
   
5. Check specific student:
   CALL VerifyStudentInsert(123);

6. Monitor performance:
   SELECT TABLE_NAME, size_mb FROM INFORMATION_SCHEMA.TABLES 
   WHERE TABLE_SCHEMA = 'placement_system_er';

7. Check recent activity:
   SELECT DATE(created_at) as registration_date, COUNT(*) as daily_registrations
   FROM student_details
   WHERE created_at >= DATE_SUB(CURDATE(), INTERVAL 7 DAY)
   GROUP BY DATE(created_at);
*/
