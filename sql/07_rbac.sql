-- ---------------------------------------------------------
-- Role-Based Access Control (RBAC) Schema & Test Cases
-- ---------------------------------------------------------
USE placement_system;

-- 1. Create Roles Table
CREATE TABLE IF NOT EXISTS roles (
    role_id INT AUTO_INCREMENT PRIMARY KEY,
    role_name VARCHAR(50) UNIQUE NOT NULL
);

-- 2. Create Permissions Table
CREATE TABLE IF NOT EXISTS permissions (
    permission_id INT AUTO_INCREMENT PRIMARY KEY,
    permission_name VARCHAR(100) UNIQUE NOT NULL
);

-- 3. Create Role_Permissions Mapping Table
CREATE TABLE IF NOT EXISTS role_permissions (
    role_id INT,
    permission_id INT,
    PRIMARY KEY (role_id, permission_id),
    FOREIGN KEY (role_id) REFERENCES roles(role_id) ON DELETE CASCADE,
    FOREIGN KEY (permission_id) REFERENCES permissions(permission_id) ON DELETE CASCADE
);

-- 4. Unified Users Table (Extending or overriding existing one)
CREATE TABLE IF NOT EXISTS unified_users (
    user_id INT AUTO_INCREMENT PRIMARY KEY,
    username VARCHAR(50) UNIQUE NOT NULL,
    password_hash VARCHAR(255) NOT NULL,
    email VARCHAR(100) UNIQUE NOT NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    is_active BOOLEAN DEFAULT TRUE
);

-- 5. User_Roles Mapping Table
CREATE TABLE IF NOT EXISTS user_roles (
    user_id INT,
    role_id INT,
    PRIMARY KEY (user_id, role_id),
    FOREIGN KEY (user_id) REFERENCES unified_users(user_id) ON DELETE CASCADE,
    FOREIGN KEY (role_id) REFERENCES roles(role_id) ON DELETE CASCADE
);

-- ---------------------------------------------------------
-- Sample Data Insertion
-- ---------------------------------------------------------

-- Insert Standard Roles
INSERT IGNORE INTO roles (role_name) VALUES 
('Admin'), 
('Faculty'), 
('Student'), 
('Company HR');

-- Insert Granular Permissions
INSERT IGNORE INTO permissions (permission_name) VALUES 
('manage_users'),
('create_student'),
('view_students'),
('view_eligible_students'),
('create_company'),
('view_companies'),
('manage_placements');

-- Map Permissions to Roles
-- Map for Admin
INSERT IGNORE INTO role_permissions (role_id, permission_id)
SELECT r.role_id, p.permission_id 
FROM roles r, permissions p 
WHERE r.role_name = 'Admin';

-- Map for Faculty
INSERT IGNORE INTO role_permissions (role_id, permission_id)
SELECT r.role_id, p.permission_id 
FROM roles r, permissions p 
WHERE r.role_name = 'Faculty' 
AND p.permission_name IN ('view_students', 'view_companies', 'manage_placements');

-- Map for Company HR
INSERT IGNORE INTO role_permissions (role_id, permission_id)
SELECT r.role_id, p.permission_id 
FROM roles r, permissions p 
WHERE r.role_name = 'Company HR' 
AND p.permission_name IN ('view_eligible_students', 'view_students');

-- ---------------------------------------------------------
-- Demo Queries for Enforcing Access Control
-- ---------------------------------------------------------

-- Q: Does User X have Permission Y? 
-- Example: Does 'hr_user' have 'view_eligible_students' ?
/*
SELECT COUNT(*) > 0 AS has_permission 
FROM unified_users u
JOIN user_roles ur ON u.user_id = ur.user_id
JOIN roles r ON ur.role_id = r.role_id
JOIN role_permissions rp ON r.role_id = rp.role_id
JOIN permissions p ON rp.permission_id = p.permission_id
WHERE u.username = 'hr_user' AND p.permission_name = 'view_eligible_students';
*/
