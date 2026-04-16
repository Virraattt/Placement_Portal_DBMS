"""
Company Service Layer
All SQL queries related to companies and company skills.
"""
import logging
from placement.db import Database

logger = logging.getLogger(__name__)


def get_companies_paginated(search_query='', page=1, limit=20, sort_by='company_id', order='desc'):
    """Fetch companies with optional search, sorting, and pagination."""
    offset = (page - 1) * limit
    where_clause = ""
    params = []

    if search_query:
        where_clause = "WHERE c.company_name LIKE %s OR c.industry LIKE %s OR c.location LIKE %s"
        p = f"%{search_query}%"
        params.extend([p, p, p])

    count_query = f"""
        SELECT COUNT(*) as total FROM companies c {where_clause}
    """
    count_result = Database.execute_query(count_query, tuple(params) if params else None)
    total = count_result[0]['total'] if count_result else 0
    total_pages = max(1, (total + limit - 1) // limit)

    # Handle Sorting
    valid_sorts = {
        'company_id': 'c.company_id',
        'company_name': 'c.company_name',
        'industry': 'c.industry',
        'location': 'c.location',
        'min_cgpa': 'c.min_cgpa'
    }
    sort_col = valid_sorts.get(sort_by, 'c.company_id')
    order_dir = 'ASC' if order.lower() == 'asc' else 'DESC'

    list_query = f"""
        SELECT c.company_id, c.company_name, c.min_cgpa, c.industry, c.location,
               c.contact_email,
               COUNT(DISTINCT cs.skill_id) as skill_count,
               COUNT(DISTINCT pr.result_id) as placement_count
        FROM companies c
        LEFT JOIN company_skills cs ON c.company_id = cs.company_id
        LEFT JOIN placement_results pr ON c.company_id = pr.company_id
        {where_clause}
        GROUP BY c.company_id
        ORDER BY {sort_col} {order_dir}
        LIMIT %s OFFSET %s
    """
    list_params = params + [limit, offset]
    companies = Database.execute_query(list_query, tuple(list_params))
    return companies, total, total_pages


def get_company_by_id(company_id):
    """Fetch a single company by ID."""
    result = Database.execute_query(
        "SELECT * FROM companies WHERE company_id = %s", (company_id,)
    )
    return result[0] if result else None


def create_company(company_name, min_cgpa, industry='', location='', contact_email='', description=''):
    """Insert a new company; return new company_id."""
    query = """
        INSERT INTO companies (company_name, min_cgpa, industry, location, contact_email, description)
        VALUES (%s, %s, %s, %s, %s, %s)
    """
    connection = Database.get_connection()
    try:
        cursor = connection.cursor()
        cursor.execute(query, (company_name, min_cgpa, industry, location, contact_email, description))
        connection.commit()
        new_id = cursor.lastrowid
        cursor.close()
        logger.info(f"[DB] Inserted company ID: {new_id} — name={company_name}")
        print(f"[DB] Inserted company ID: {new_id} — name={company_name}")
        # Verification
        verify = Database.execute_query(
            "SELECT company_id, company_name FROM companies ORDER BY company_id DESC LIMIT 1"
        )
        if verify:
            print(f"[DB] Verification — latest company: {verify[0]}")
        return new_id
    finally:
        if connection and connection.is_connected():
            connection.close()


def update_company(company_id, company_name, min_cgpa, industry='', location='', contact_email='', description=''):
    """Update an existing company."""
    query = """
        UPDATE companies SET company_name=%s, min_cgpa=%s, industry=%s,
               location=%s, contact_email=%s, description=%s
        WHERE company_id=%s
    """
    Database.execute_update(
        query, (company_name, min_cgpa, industry, location, contact_email, description, company_id)
    )
    logger.info(f"[DB] Updated company ID: {company_id}")
    print(f"[DB] Updated company ID: {company_id}")


def delete_company(company_id):
    """Delete a company."""
    Database.execute_update("DELETE FROM companies WHERE company_id=%s", (company_id,))
    logger.info(f"[DB] Deleted company ID: {company_id}")
    print(f"[DB] Deleted company ID: {company_id}")


def get_company_skills(company_id):
    """Get skills required by a company."""
    return Database.execute_query("""
        SELECT s.skill_id, s.skill_name, cs.required_level
        FROM company_skills cs
        JOIN skills s ON cs.skill_id = s.skill_id
        WHERE cs.company_id = %s
        ORDER BY s.skill_name
    """, (company_id,))


def add_company_skill(company_id, skill_id, required_level=1):
    """Add a required skill to a company."""
    query = """
        INSERT INTO company_skills (company_id, skill_id, required_level)
        VALUES (%s, %s, %s)
        ON DUPLICATE KEY UPDATE required_level=%s
    """
    Database.execute_update(query, (company_id, skill_id, required_level, required_level))
    logger.info(f"[DB] Added skill {skill_id} to company {company_id}")
    print(f"[DB] Added company skill — company_id={company_id}, skill_id={skill_id}")


def remove_company_skill(company_id, skill_id):
    """Remove a required skill from a company."""
    Database.execute_update(
        "DELETE FROM company_skills WHERE company_id=%s AND skill_id=%s",
        (company_id, skill_id)
    )
    logger.info(f"[DB] Removed skill {skill_id} from company {company_id}")
    print(f"[DB] Removed company skill — company_id={company_id}, skill_id={skill_id}")


def get_all_skills():
    """Return all skills for dropdown."""
    return Database.execute_query("SELECT skill_id, skill_name, category FROM skills ORDER BY skill_name")


def get_all_companies():
    """Return all companies as lightweight list for dropdowns."""
    return Database.execute_query("SELECT company_id, company_name FROM companies ORDER BY company_name")
