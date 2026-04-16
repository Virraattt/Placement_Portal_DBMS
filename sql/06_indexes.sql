-- ============================================================
-- 06_indexes.sql  — Performance indexes for large datasets
-- Run this ONCE against the placement_system database.
-- Safe to run multiple times (uses CREATE INDEX IF NOT EXISTS
-- or equivalent DROP + CREATE pattern)
-- ============================================================

USE placement_system;

-- Students
ALTER TABLE students ADD INDEX IF NOT EXISTS idx_students_dept   (dept_id);
ALTER TABLE students ADD INDEX IF NOT EXISTS idx_students_name   (name);
ALTER TABLE students ADD INDEX IF NOT EXISTS idx_students_email  (email);
ALTER TABLE students ADD INDEX IF NOT EXISTS idx_students_year   (passout_year);

-- Student academics
ALTER TABLE student_academics ADD INDEX IF NOT EXISTS idx_sa_cgpa       (cgpa);
ALTER TABLE student_academics ADD INDEX IF NOT EXISTS idx_sa_student    (student_id);

-- Placement results
ALTER TABLE placement_results ADD INDEX IF NOT EXISTS idx_pr_company    (company_id);
ALTER TABLE placement_results ADD INDEX IF NOT EXISTS idx_pr_student    (student_id);
ALTER TABLE placement_results ADD INDEX IF NOT EXISTS idx_pr_status     (status);

-- Student skills
ALTER TABLE student_skills ADD INDEX IF NOT EXISTS idx_ss_student (student_id);
ALTER TABLE student_skills ADD INDEX IF NOT EXISTS idx_ss_skill   (skill_id);

-- Company skills
ALTER TABLE company_skills ADD INDEX IF NOT EXISTS idx_cs_company (company_id);
ALTER TABLE company_skills ADD INDEX IF NOT EXISTS idx_cs_skill   (skill_id);

-- Departments
ALTER TABLE departments ADD INDEX IF NOT EXISTS idx_dept_name (dept_name);

-- Placements per company fast lookup
ALTER TABLE placement_results ADD INDEX IF NOT EXISTS idx_pr_co_status (company_id, status);

SELECT 'Indexes applied successfully — performance optimised for 10k+ records' AS message;
