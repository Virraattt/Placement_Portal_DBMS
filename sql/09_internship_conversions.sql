-- ---------------------------------------------------------
-- Phase 3: Internship-to-Placement Conversions
-- ---------------------------------------------------------
USE placement_system;

-- 1. Extend the internships table
ALTER TABLE internships 
ADD COLUMN conversion_status ENUM('Converted', 'Not Converted', 'Pending') DEFAULT 'Pending',
ADD COLUMN converted_placement_id INT DEFAULT NULL;

-- 2. Add Foreign Key for conversion tracking
-- Ensuring we can trace back exactly which placement resulted from this internship
ALTER TABLE internships
ADD CONSTRAINT fk_internship_placement 
FOREIGN KEY (converted_placement_id) REFERENCES placement_results(result_id) ON DELETE SET NULL;

-- 3. Reporting Query: Conversion Rates by Department
-- This view aggregates conversion percentages
CREATE OR REPLACE VIEW vw_internship_conversion_rates AS
SELECT 
    d.dept_name,
    COUNT(i.internship_id) AS total_internships,
    SUM(CASE WHEN i.conversion_status = 'Converted' THEN 1 ELSE 0 END) AS converted_count,
    ROUND((SUM(CASE WHEN i.conversion_status = 'Converted' THEN 1 ELSE 0 END) / COUNT(i.internship_id)) * 100, 2) AS conversion_percentage
FROM internships i
JOIN students s ON i.student_id = s.student_id
JOIN departments d ON s.dept_id = d.dept_id
GROUP BY d.dept_name;

-- 4. Reporting Query: Track particular student's lifecycle
/*
SELECT 
    s.name, 
    c_intern.company_name AS intern_company, 
    i.conversion_status, 
    c_place.company_name AS placed_company,
    p.status AS final_placement_status
FROM internships i
JOIN students s ON i.student_id = s.student_id
JOIN companies c_intern ON i.company_id = c_intern.company_id
LEFT JOIN placement_results p ON i.converted_placement_id = p.result_id
LEFT JOIN companies c_place ON p.company_id = c_place.company_id
WHERE s.student_id = 1; 
*/
