"""
Companies Blueprint — uses company_service and the canonical v2 schema tables.
Tables: companies, company_skills, skills
"""
import re
import logging
from flask import Blueprint, render_template, request, redirect, url_for, flash
from placement.db import Database
from placement.services import company_service

logger = logging.getLogger(__name__)
companies_bp = Blueprint('companies', __name__)


# ─────────────────────────────────────────────
#  LIST (paginated + searchable)
# ─────────────────────────────────────────────
@companies_bp.route('/')
def companies():
    """Manage Companies — paginated list with search."""
    try:
        page = request.args.get('page', 1, type=int)
        search_query = request.args.get('q', '').strip()
        sort_by = request.args.get('sort_by', 'company_id')
        order = request.args.get('order', 'desc')
        companies_list, total, total_pages = company_service.get_companies_paginated(
            search_query=search_query, page=page, sort_by=sort_by, order=order
        )
        return render_template(
            'admin/companies.html',
            companies=companies_list,
            page=page,
            total_pages=total_pages,
            total=total,
            search_query=search_query,
            sort_by=sort_by,
            order=order,
        )
    except Exception as e:
        logger.error(f"Error loading companies: {e}", exc_info=True)
        flash("Error loading companies list.", "danger")
        return render_template('admin/companies.html', companies=[], page=1, total_pages=1, total=0, search_query='')


# ─────────────────────────────────────────────
#  CREATE
# ─────────────────────────────────────────────
@companies_bp.route('/create', methods=['GET', 'POST'])
def create_company():
    """Create a new company."""
    try:
        if request.method == 'POST':
            company_name  = request.form.get('company_name', '').strip()
            min_cgpa      = request.form.get('min_cgpa', '').strip()
            industry      = request.form.get('industry', '').strip()
            location      = request.form.get('location', '').strip()
            contact_email = request.form.get('contact_email', '').strip()
            description   = request.form.get('description', '').strip()

            errors = []
            if not company_name:
                errors.append("Company name is required.")
            if not min_cgpa:
                errors.append("Minimum CGPA is required.")
            else:
                try:
                    min_cgpa_val = float(min_cgpa)
                    if min_cgpa_val < 0 or min_cgpa_val > 10:
                        errors.append("Min CGPA must be between 0 and 10.")
                except ValueError:
                    errors.append("Min CGPA must be a valid number.")
            if contact_email and not re.match(r"[^@]+@[^@]+\.[^@]+", contact_email):
                errors.append("Invalid contact email format.")

            if errors:
                for err in errors:
                    flash(err, "danger")
                return render_template('admin/create_company.html')

            new_id = company_service.create_company(
                company_name, min_cgpa_val, industry, location, contact_email, description
            )
            flash(f'Company created successfully! (ID: {new_id})', 'success')
            return redirect(url_for('companies.companies'))

        return render_template('admin/create_company.html')
    except Exception as e:
        logger.error(f"Error creating company: {e}", exc_info=True)
        flash("Error creating company.", "danger")
        return redirect(url_for('companies.companies'))


# ─────────────────────────────────────────────
#  EDIT
# ─────────────────────────────────────────────
@companies_bp.route('/<int:company_id>/edit', methods=['GET', 'POST'])
def edit_company(company_id):
    """Edit an existing company."""
    try:
        if request.method == 'POST':
            company_name  = request.form.get('company_name', '').strip()
            min_cgpa      = request.form.get('min_cgpa', '').strip()
            industry      = request.form.get('industry', '').strip()
            location      = request.form.get('location', '').strip()
            contact_email = request.form.get('contact_email', '').strip()
            description   = request.form.get('description', '').strip()

            errors = []
            if not company_name:
                errors.append("Company name is required.")
            if not min_cgpa:
                errors.append("Minimum CGPA is required.")
            else:
                try:
                    min_cgpa_val = float(min_cgpa)
                    if min_cgpa_val < 0 or min_cgpa_val > 10:
                        errors.append("Min CGPA must be between 0 and 10.")
                except ValueError:
                    errors.append("Min CGPA must be a valid number.")

            if errors:
                for err in errors:
                    flash(err, "danger")
                return redirect(url_for('companies.edit_company', company_id=company_id))

            company_service.update_company(
                company_id, company_name, min_cgpa_val,
                industry, location, contact_email, description
            )
            flash('Company updated successfully!', 'success')
            return redirect(url_for('companies.companies'))

        company = company_service.get_company_by_id(company_id)
        if not company:
            flash('Company not found!', 'danger')
            return redirect(url_for('companies.companies'))

        return render_template('admin/edit_company.html', company=company)
    except Exception as e:
        logger.error(f"Error editing company {company_id}: {e}", exc_info=True)
        flash("Error updating company.", "danger")
        return redirect(url_for('companies.companies'))


# ─────────────────────────────────────────────
#  DELETE
# ─────────────────────────────────────────────
@companies_bp.route('/<int:company_id>/delete', methods=['POST'])
def delete_company(company_id):
    """Delete a company."""
    try:
        company_service.delete_company(company_id)
        flash('Company deleted successfully!', 'success')
    except Exception as e:
        logger.error(f"Error deleting company {company_id}: {e}", exc_info=True)
        flash("Error deleting company.", "danger")
    return redirect(url_for('companies.companies'))


# ─────────────────────────────────────────────
#  COMPANY SKILLS (Table: company_skills)
# ─────────────────────────────────────────────
@companies_bp.route('/<int:company_id>/skills')
def company_skills(company_id):
    """Manage required skills for a company."""
    try:
        company = company_service.get_company_by_id(company_id)
        if not company:
            flash('Company not found!', 'danger')
            return redirect(url_for('companies.companies'))

        skills_required = company_service.get_company_skills(company_id)
        all_skills = company_service.get_all_skills()
        return render_template('admin/company_skills.html',
                               company=company,
                               skills_required=skills_required,
                               all_skills=all_skills)
    except Exception as e:
        logger.error(f"Error loading company skills for {company_id}: {e}", exc_info=True)
        flash("Error loading company skills.", "danger")
        return redirect(url_for('companies.companies'))


@companies_bp.route('/<int:company_id>/skills/add', methods=['POST'])
def add_company_skill(company_id):
    """Add a required skill to a company."""
    try:
        skill_id = request.form.get('skill_id')
        required_level = request.form.get('required_level', 1)
        if not skill_id:
            flash("Skill is required.", "danger")
        else:
            company_service.add_company_skill(company_id, skill_id, int(required_level))
            flash('Skill added to company requirements!', 'success')
    except Exception as e:
        logger.error(f"Error adding company skill: {e}", exc_info=True)
        flash("Error adding skill.", "danger")
    return redirect(url_for('companies.company_skills', company_id=company_id))


@companies_bp.route('/<int:company_id>/skills/<int:skill_id>/remove', methods=['POST'])
@companies_bp.route('/<int:company_id>/skills/<int:skill_id>/remove', methods=['POST'])
def remove_company_skill(company_id, skill_id):
    """Remove a required skill from a company."""
    try:
        company_service.remove_company_skill(company_id, skill_id)
        flash('Skill removed from company requirements.', 'success')
    except Exception as e:
        logger.error(f"Error removing company skill: {e}", exc_info=True)
        flash("Error removing skill.", "danger")
    return redirect(url_for('companies.company_skills', company_id=company_id))

# ─────────────────────────────────────────────
#  ELIGIBLE STUDENTS (Automated Engine)
# ─────────────────────────────────────────────
@companies_bp.route('/<int:company_id>/eligible-students')
def eligible_students(company_id):
    """View students eligible for this company based on the Eligibility Engine."""
    try:
        company = company_service.get_company_by_id(company_id)
        if not company:
            flash('Company not found!', 'danger')
            return redirect(url_for('companies.companies'))
            
        # Call the auto-engine once to be sure it's up to date
        Database.execute_update("CALL calculate_eligibility(%s)", (company_id,))

        eligible_list = Database.execute_query("""
            SELECT s.student_id, s.name, s.email, s.cgpa, d.dept_name, e.eligibility_status
            FROM eligibility_results e
            JOIN students s ON e.student_id = s.student_id
            LEFT JOIN departments d ON s.dept_id = d.dept_id
            WHERE e.company_id = %s
            ORDER BY s.cgpa DESC
        """, (company_id,))
        
        return render_template('admin/eligible_students.html', 
                               company=company, 
                               eligible_students=eligible_list)
    except Exception as e:
        logger.error(f"Error loading eligible students for {company_id}: {e}", exc_info=True)
        flash("Error loading eligible students.", "danger")
        return redirect(url_for('companies.companies'))

