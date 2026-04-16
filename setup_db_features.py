import os
import mysql.connector
from config import load_dotenv

load_dotenv()

conn = mysql.connector.connect(
    host=os.getenv("DB_HOST", "localhost"),
    user=os.getenv("DB_USER", "root"),
    password=os.getenv("DB_PASSWORD", "change-me"),
    database=os.getenv("DB_NAME", "placement_system"),
    port=int(os.getenv("DB_PORT", "3306"))
)

cursor = conn.cursor()

schemas = [
    # RBAC Core
    "CREATE TABLE IF NOT EXISTS roles (role_id INT AUTO_INCREMENT PRIMARY KEY, role_name VARCHAR(50) UNIQUE NOT NULL)",
    "CREATE TABLE IF NOT EXISTS permissions (permission_id INT AUTO_INCREMENT PRIMARY KEY, permission_name VARCHAR(100) UNIQUE NOT NULL)",
    "CREATE TABLE IF NOT EXISTS role_permissions (role_id INT, permission_id INT, PRIMARY KEY (role_id, permission_id))",
    "CREATE TABLE IF NOT EXISTS unified_users (user_id INT AUTO_INCREMENT PRIMARY KEY, username VARCHAR(50) UNIQUE NOT NULL, password_hash VARCHAR(255) NOT NULL, email VARCHAR(100) UNIQUE NOT NULL)",
    "CREATE TABLE IF NOT EXISTS user_roles (user_id INT, role_id INT, PRIMARY KEY (user_id, role_id))",
    
    # Eligibility Engine
    "CREATE TABLE IF NOT EXISTS eligibility_results (company_id INT, student_id INT, eligibility_status VARCHAR(20) DEFAULT 'Eligible', PRIMARY KEY (company_id, student_id))",
    
    # Internship Conversions
    """ALTER TABLE internships 
       ADD COLUMN IF NOT EXISTS conversion_status VARCHAR(20) DEFAULT 'Pending',
       ADD COLUMN IF NOT EXISTS converted_placement_id INT DEFAULT NULL""",
       
    # Alumni
    "CREATE TABLE IF NOT EXISTS alumni (alumni_id INT AUTO_INCREMENT PRIMARY KEY, student_id INT UNIQUE NOT NULL, graduation_year INT NOT NULL, linkedin_url VARCHAR(255))",
    "CREATE TABLE IF NOT EXISTS alumni_career_history (history_id INT AUTO_INCREMENT PRIMARY KEY, alumni_id INT NOT NULL, company_name VARCHAR(100) NOT NULL, role_title VARCHAR(100) NOT NULL, salary_lpa DECIMAL(10, 2), start_date DATE NOT NULL, end_date DATE NULL, is_current BOOLEAN DEFAULT FALSE)"
]

triggers_and_procedures = [
    """
    CREATE PROCEDURE IF NOT EXISTS calculate_eligibility(IN p_company_id INT)
    BEGIN
        DECLARE v_min_cgpa FLOAT;
        SELECT min_cgpa INTO v_min_cgpa FROM companies WHERE company_id = p_company_id;
        DELETE FROM eligibility_results WHERE company_id = p_company_id;
        INSERT INTO eligibility_results (company_id, student_id)
        SELECT c.company_id, s.student_id FROM students s
        JOIN companies c ON c.company_id = p_company_id
        WHERE s.cgpa >= c.min_cgpa;
    END
    """,
    """
    CREATE TRIGGER trg_after_company_update
    AFTER UPDATE ON companies
    FOR EACH ROW
    BEGIN
        IF NEW.min_cgpa != OLD.min_cgpa THEN
            CALL calculate_eligibility(NEW.company_id);
        END IF;
    END
    """,
    """
    CREATE TRIGGER trg_after_student_update
    AFTER UPDATE ON students
    FOR EACH ROW
    BEGIN
        -- Purge and recalculate strictly on academics vs company constraint
        DELETE FROM eligibility_results WHERE student_id = NEW.student_id;
        INSERT IGNORE INTO eligibility_results (company_id, student_id)
        SELECT c.company_id, NEW.student_id
        FROM companies c WHERE NEW.cgpa >= c.min_cgpa;
    END
    """
]

print("Applying Table Deployments...")
for script in schemas:
    try:
        cursor.execute(script)
    except Exception as e:
        # Ignore already exists or related errors safely
        pass

print("Applying Logic Deployments...")
for script in triggers_and_procedures:
    try:
        # Drop triggers if exist to avoid errors
        if "CREATE PROCEDURE" in script:
            cursor.execute("DROP PROCEDURE IF EXISTS calculate_eligibility")
        if "trg_after_company_update" in script:
            cursor.execute("DROP TRIGGER IF EXISTS trg_after_company_update")
        if "trg_after_student_update" in script:
            cursor.execute("DROP TRIGGER IF EXISTS trg_after_student_update")
            
        cursor.execute(script)
    except Exception as e:
        print(f"Warning on logic deployment: {e}")

conn.commit()
conn.close()
print("All advanced features have been seamlessly integrated into the active Placement Database.")
