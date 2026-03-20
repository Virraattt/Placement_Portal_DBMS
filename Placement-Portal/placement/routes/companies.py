import logging
from flask import Blueprint, render_template, request, redirect, url_for, flash
from placement.db import Database

logger = logging.getLogger(__name__)
companies_bp = Blueprint('companies', __name__)

@companies_bp.route('/admin/companies')
def companies():
    """Manage Companies - List all companies"""
    try:
        companies_list = Database.execute_query("SELECT company_id, company_name, min_cgpa FROM company")
        return render_template('admin/companies.html', companies=companies_list)
    except Exception as e:
        logger.error(f"Error loading companies: {e}", exc_info=True)
        flash("An unexpected error occurred while loading the companies list.", "danger")
        return render_template('admin/companies.html', companies=[])

@companies_bp.route('/admin/companies/create', methods=['GET', 'POST'])
def create_company():
    """Create new company"""
    try:
        if request.method == 'POST':
            company_name = request.form.get('company_name', '').strip()
            min_cgpa = request.form.get('min_cgpa', '').strip()
            
            if not company_name or not min_cgpa:
                flash("All fields are required.", "danger")
                return redirect(url_for('companies.create_company'))
                
            query = "INSERT INTO company (company_name, min_cgpa) VALUES (%s, %s)"
            Database.execute_update(query, (company_name, min_cgpa))
            
            flash('Company created successfully!', 'success')
            return redirect(url_for('companies.companies'))
        
        return render_template('admin/create_company.html')
    except Exception as e:
        logger.error(f"Error creating company: {e}", exc_info=True)
        flash("An unexpected error occurred while creating the company.", "danger")
        return redirect(url_for('companies.companies'))

@companies_bp.route('/admin/companies/<int:company_id>/edit', methods=['GET', 'POST'])
def edit_company(company_id):
    """Edit existing company"""
    try:
        if request.method == 'POST':
            company_name = request.form.get('company_name', '').strip()
            min_cgpa = request.form.get('min_cgpa', '').strip()
            
            if not company_name or not min_cgpa:
                flash("All fields are required.", "danger")
                return redirect(url_for('companies.edit_company', company_id=company_id))
            
            query = "UPDATE company SET company_name=%s, min_cgpa=%s WHERE company_id=%s"
            Database.execute_update(query, (company_name, min_cgpa, company_id))
            
            flash('Company updated successfully!', 'success')
            return redirect(url_for('companies.companies'))
        
        company = Database.execute_query("SELECT * FROM company WHERE company_id=%s", (company_id,))
        
        if not company:
            flash('Company not found!', 'danger')
            return redirect(url_for('companies.companies'))
        
        return render_template('admin/edit_company.html', company=company[0])
    except Exception as e:
        logger.error(f"Error editing company: {e}", exc_info=True)
        flash("An unexpected error occurred while updating the company.", "danger")
        return redirect(url_for('companies.companies'))

@companies_bp.route('/admin/companies/<int:company_id>/delete', methods=['POST'])
def delete_company(company_id):
    """Delete company"""
    try:
        Database.execute_update("DELETE FROM company WHERE company_id=%s", (company_id,))
        flash('Company deleted successfully!', 'success')
    except Exception as e:
        logger.error(f"Error deleting company: {e}", exc_info=True)
        flash("An unexpected error occurred while deleting the company.", "danger")
    
    return redirect(url_for('companies.companies'))
