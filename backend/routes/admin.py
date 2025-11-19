import csv
from datetime import datetime
from io import StringIO

from flask import Blueprint, jsonify, make_response, request

from crud import (
    approve_pending_report,
    create_notification,
    get_crimes,
    get_forecasts,
    get_pending_reports,
    list_users,
    reject_pending_report,
    update_user_admin,
)
from database import get_db
from ml.anomaly import generate_anomalies, get_anomalies_with_crime_details
from ml.hotspot import generate_forecast
from schemas import PendingDecision, UserAdminUpdate

admin_bp = Blueprint("admin", __name__)


def _serialize_report(report):
    return {
        "report_id": report.report_id,
        "user_id": report.user_id,
        "type": report.type,
        "city": report.city,
        "state": report.state,
        "date": report.date.isoformat() if report.date else None,
        "severity": report.severity,
        "description": report.description,
        "ip_address": report.ip_address,
        "status": report.status,
        "evidence_path": report.evidence_path,
        "created_at": report.created_at.isoformat() if report.created_at else None,
        "updated_at": report.updated_at.isoformat() if report.updated_at else None,
        "reviewed_by": report.reviewed_by,
        "reviewed_at": report.reviewed_at.isoformat() if report.reviewed_at else None,
        "decision_notes": report.decision_notes,
        "approved_crime_id": report.approved_crime_id,
    }


def _serialize_user(user):
    return {
        "id": user.id,
        "username": user.username,
        "email": user.email,
        "role": user.role,
        "is_banned": user.is_banned,
        "created_at": user.created_at.isoformat() if user.created_at else None,
    }


@admin_bp.route("/pending", methods=["GET"])
def list_pending_reports():
    status = request.args.get("status")
    db = next(get_db())
    reports = get_pending_reports(db, status)
    return jsonify([_serialize_report(r) for r in reports])


@admin_bp.route("/pending/<int:report_id>/approve", methods=["POST"])
def approve_report(report_id):
    data = request.get_json(silent=True) or {}
    decision = PendingDecision(**data) if data else PendingDecision()
    db = next(get_db())
    report, crime = approve_pending_report(db, report_id, decision.reviewer, decision.notes)
    if not report:
        return jsonify({"message": "Report not found"}), 404
    if report.user_id:
        create_notification(db, report.user_id, f"Your report #{report.report_id} was approved by {decision.reviewer or 'admin'}.")
    return jsonify({
        "report": _serialize_report(report),
        "crime": {
            "crime_id": crime.crime_id,
            "type": crime.type,
            "city": crime.city,
            "state": crime.state,
            "date": crime.date.isoformat() if crime.date else None,
            "severity": crime.severity,
            "description": crime.description,
            "ip_address": crime.ip_address,
        } if crime else None
    })


@admin_bp.route("/pending/<int:report_id>/reject", methods=["POST"])
def reject_report(report_id):
    data = request.get_json(silent=True) or {}
    decision = PendingDecision(**data) if data else PendingDecision()
    db = next(get_db())
    report = reject_pending_report(db, report_id, decision.reviewer, decision.notes)
    if not report:
        return jsonify({"message": "Report not found"}), 404
    if report.user_id:
        create_notification(db, report.user_id, f"Your report #{report.report_id} was rejected by {decision.reviewer or 'admin'}.")
    return jsonify(_serialize_report(report))


@admin_bp.route("/users", methods=["GET"])
def get_users():
    db = next(get_db())
    users = list_users(db)
    return jsonify([_serialize_user(u) for u in users])


@admin_bp.route("/users/<int:user_id>", methods=["PATCH"])
def update_user(user_id):
    payload = request.get_json()
    if not payload:
        return jsonify({"message": "No changes provided"}), 400
    update_data = UserAdminUpdate(**payload)
    db = next(get_db())
    user = update_user_admin(db, user_id, update_data.role, update_data.is_banned)
    if not user:
        return jsonify({"message": "User not found"}), 404
    return jsonify(_serialize_user(user))


@admin_bp.route("/ml/anomalies/run", methods=["POST"])
def admin_run_anomalies():
    db = next(get_db())
    result = generate_anomalies(db, None)
    return jsonify(result)


@admin_bp.route("/ml/forecasts/run", methods=["POST"])
def admin_run_forecasts():
    db = next(get_db())
    result = generate_forecast(db)
    return jsonify(result)


@admin_bp.route("/ml/summary", methods=["GET"])
def admin_ml_summary():
    db = next(get_db())
    crimes = get_crimes(db)
    pending = get_pending_reports(db, "PENDING")
    anomalies = get_anomalies_with_crime_details(db)
    forecasts = get_forecasts(db)
    return jsonify({
        "total_crimes": len(crimes),
        "pending_reports": len(pending),
        "anomalies": len(anomalies),
        "forecasts": len(forecasts),
    })


def _build_export_payload(resource: str, db):
    if resource == "crimes":
        return [{
            "crime_id": c.crime_id,
            "type": c.type,
            "city": c.city,
            "state": c.state,
            "date": c.date.isoformat() if c.date else None,
            "severity": c.severity,
            "description": c.description,
            "ip_address": c.ip_address,
        } for c in get_crimes(db)]
    if resource == "anomalies":
        return get_anomalies_with_crime_details(db)
    if resource == "forecasts":
        return [{
            "id": f.id,
            "city": f.city,
            "state": f.state,
            "month": f.month,
            "risk_score": f.risk_score,
            "label": f.label,
            "created_at": f.created_at.isoformat() if f.created_at else None,
        } for f in get_forecasts(db)]
    if resource == "pending_reports":
        return [_serialize_report(r) for r in get_pending_reports(db)]
    raise ValueError("Unsupported resource")


@admin_bp.route("/reports/export", methods=["GET"])
def export_reports():
    resource = request.args.get("resource", "crimes")
    fmt = request.args.get("format", "csv").lower()
    db = next(get_db())
    try:
        data = _build_export_payload(resource, db)
    except ValueError:
        return jsonify({"message": "Unsupported resource type"}), 400

    timestamp = datetime.utcnow().strftime("%Y%m%d%H%M%S")
    filename = f"{resource}-{timestamp}.{fmt}"

    if fmt == "csv":
        output = StringIO()
        fieldnames = data[0].keys() if data else ["message"]
        writer = csv.DictWriter(output, fieldnames=fieldnames)
        writer.writeheader()
        for row in data:
            writer.writerow(row)
        response = make_response(output.getvalue())
        response.headers["Content-Type"] = "text/csv"
        response.headers["Content-Disposition"] = f"attachment; filename={filename}"
        return response

    return jsonify({"message": "Unsupported format. Only CSV exports are available."}), 400

