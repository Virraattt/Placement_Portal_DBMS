USE placement_system;

-- Q1: Create placement_officer user
CREATE USER 'placement_officer'@'localhost'
IDENTIFIED BY 'StrongPass123';

-- Q2: Grant DML on placement_system
GRANT SELECT, INSERT, UPDATE, DELETE
ON placement_system.*
TO 'placement_officer'@'localhost';

-- Q3: Create read-only user
CREATE USER 'placement_viewer'@'localhost'
IDENTIFIED BY 'ViewOnly123';

-- Q4: Grant SELECT to viewer
GRANT SELECT
ON placement_system.*
TO 'placement_viewer'@'localhost';

-- Q5: Revoke DELETE from placement_officer
REVOKE DELETE
ON placement_system.*
FROM 'placement_officer'@'localhost';

-- Q6: Show grants for placement_officer
SHOW GRANTS FOR 'placement_officer'@'localhost';

-- Q7: Grant SELECT on students to viewer
GRANT SELECT
ON placement_system.students
TO 'placement_viewer'@'localhost';

-- Q8: Revoke that SELECT
REVOKE SELECT
ON placement_system.students
FROM 'placement_viewer'@'localhost';

-- Q9: Drop viewer user
DROP USER 'placement_viewer'@'localhost';

-- Q10: Drop placement_officer user
DROP USER 'placement_officer'@'localhost';

-- Q11: Create role (MySQL 8+)
CREATE ROLE 'placement_role';

-- Q12: Grant privileges to role
GRANT SELECT, INSERT, UPDATE, DELETE
ON placement_system.*
TO 'placement_role';

-- Q13: Grant role to 'app_user'
GRANT 'placement_role' TO 'app_user'@'localhost';

-- Q14: Set default role
SET DEFAULT ROLE 'placement_role' TO 'app_user'@'localhost';

-- Q15: Check current user
SELECT CURRENT_USER();
