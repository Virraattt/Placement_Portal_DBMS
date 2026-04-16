"""
Dashboard Blueprint — uses report_service for all stats and chart data.
"""
import logging
from flask import Blueprint, render_template, flash, jsonify
from placement.db import Database
from placement.services import report_service

logger = logging.getLogger(__name__)
dashboard_bp = Blueprint('dashboard', __name__)


@dashboard_bp.route('/')
@dashboard_bp.route('/dashboard')
def dashboard():
    """Admin Dashboard."""
    try:
        stats = report_service.get_dashboard_stats()
        recent_placements = report_service.get_recent_placements(limit=5)
        return render_template('admin/dashboard_light.html',
                               stats=stats,
                               recent_placements=recent_placements)
    except Exception as e:
        logger.error(f"Error loading dashboard: {e}", exc_info=True)
        flash("Error loading dashboard.", "danger")
        return render_template('admin/dashboard_light.html', stats={}, recent_placements=[])


# ═══════════════════════════════════════════
#  API routes for charts
# ═══════════════════════════════════════════

@dashboard_bp.route('/api/charts/students-per-dept')
def api_students_per_dept():
    """JSON: students per department."""
    try:
        data = report_service.get_charts_students_per_dept()
        return jsonify(data)
    except Exception as e:
        logger.error(f"API error: {e}", exc_info=True)
        return jsonify({"error": "Internal Server Error"}), 500


@dashboard_bp.route('/api/charts/placements-per-company')
def api_placements_per_company():
    """JSON: placements per company."""
    try:
        data = report_service.get_charts_placements_per_company()
        return jsonify(data)
    except Exception as e:
        logger.error(f"API error: {e}", exc_info=True)
        return jsonify({"error": "Internal Server Error"}), 500


@dashboard_bp.route('/api/charts/avg-cgpa-per-dept')
def api_avg_cgpa_per_dept():
    """JSON: average CGPA per department."""
    try:
        data = report_service.get_charts_avg_cgpa_per_dept()
        safe = [{'label': row['label'], 'value': float(row['value']) if row['value'] else 0}
                for row in data]
        return jsonify(safe)
    except Exception as e:
        logger.error(f"API error: {e}", exc_info=True)
        return jsonify({"error": "Internal Server Error"}), 500
