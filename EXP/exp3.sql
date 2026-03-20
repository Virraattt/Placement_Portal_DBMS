USE placement_system;

-- Q1: Create students_strict with multiple constraints
CREATE TABLE students_strict (
    student_id INT AUTO_INCREMENT,
    name       VARCHAR(50) NOT NULL,
    cgpa       FLOAT CHECK (cgpa BETWEEN 0 AND 10),
    email      VARCHAR(100) UNIQUE,
    dept_id    INT,
    PRIMARY KEY (student_id),
    FOREIGN KEY (dept_id) REFERENCES departments(dept_id)
);

-- Q2: Make placement_status.status NOT NULL
ALTER TABLE placement_status
MODIFY status VARCHAR(30) NOT NULL;

-- Q3: CHECK on internships.duration_months
ALTER TABLE internships
ADD CONSTRAINT chk_intern_duration
CHECK (duration_months >= 1);

-- Q4: UNIQUE constraint on companies.company_name
ALTER TABLE companies
ADD CONSTRAINT uq_company_name
UNIQUE (company_name);

-- Q5: Foreign key on placement_status.student_id
ALTER TABLE placement_status
ADD CONSTRAINT fk_ps_student
FOREIGN KEY (student_id) REFERENCES students(student_id);

-- Q6: CHECK for placement_offers.status
ALTER TABLE placement_offers
ADD CONSTRAINT chk_offer_status
CHECK (status IN ('Selected', 'Rejected', 'Waiting'));

-- Q7: Foreign key in internships.student_id
ALTER TABLE internships
ADD CONSTRAINT fk_intern_student
FOREIGN KEY (student_id) REFERENCES students(student_id);

-- Q8: Foreign key in internships.company_id
ALTER TABLE internships
ADD CONSTRAINT fk_intern_company
FOREIGN KEY (company_id) REFERENCES companies(company_id);

-- Q9: Drop CHECK on internships duration
ALTER TABLE internships
DROP CONSTRAINT chk_intern_duration;

-- Q10: Disable foreign key checks
SET FOREIGN_KEY_CHECKS = 0;

-- Q11: Enable foreign key checks
SET FOREIGN_KEY_CHECKS = 1;

-- Q12: Show constraints/indexes on companies
SHOW INDEX FROM companies;

-- Q13: Drop UNIQUE on company_name
ALTER TABLE companies
DROP INDEX uq_company_name;

-- Q14: Make skill_tests.total_marks NOT NULL
ALTER TABLE skill_tests
MODIFY total_marks INT NOT NULL;

-- Q15: Simple CHECK on student_test_results (non‑negative marks)
ALTER TABLE student_test_results
ADD CONSTRAINT chk_marks_valid
CHECK (marks_scored >= 0);
