"""
Reports Blueprint — uses report_service for all analytics.
"""
import logging
from flask import Blueprint, render_template, flash, jsonify
from placement.services import report_service

logger = logging.getLogger(__name__)
reports_bp = Blueprint('reports', __name__)


@reports_bp.route('/')
def reports():
    """Reports and Analytics page."""
    try:
        placements_per_company = report_service.get_placements_per_company()
        students_per_dept      = report_service.get_students_per_dept()
        dept_placement_rates   = report_service.get_dept_placement_rates()
        top_companies          = report_service.get_top_companies_by_salary()
        skill_demand           = report_service.get_skill_demand_stats()
        total, placed, rate    = report_service.get_placement_success_rate()

        return render_template(
            'reports/reports.html',
            placements_per_company=placements_per_company,
            students_per_dept=students_per_dept,
            dept_placement_rates=dept_placement_rates,
            top_companies=top_companies,
            skill_demand=skill_demand,
            success_rate=rate,
            total_students=total,
            placed_students=placed,
        )
    except Exception as e:
        logger.error(f"Error loading reports: {e}", exc_info=True)
        flash("Error generating reports.", "danger")
        return render_template(
            'reports/reports.html',
            placements_per_company=[],
            students_per_dept=[],
            dept_placement_rates=[],
            top_companies=[],
            skill_demand=[],
            success_rate=0,
            total_students=0,
            placed_students=0,
        )
