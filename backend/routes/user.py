import os
from datetime import datetime

from flask import Blueprint, jsonify, request, send_from_directory
from werkzeug.utils import secure_filename

from config import ALLOWED_EVIDENCE_EXTENSIONS, EVIDENCE_UPLOAD_DIR
from crud import (
    create_pending_report,
    get_notifications,
    get_user_dashboard_stats,
    get_user_reports,
    mark_notification_read,
)
from database import get_db
from schemas import PendingReportCreate

user_bp = Blueprint("user", __name__)


def _allowed_file(filename: str) -> bool:
    return "." in filename and filename.rsplit(".", 1)[1].lower() in ALLOWED_EVIDENCE_EXTENSIONS


def _serialize_report(report):
    return {
        "report_id": report.report_id,
        "type": report.type,
        "city": report.city,
        "state": report.state,
        "date": report.date.isoformat() if report.date else None,
        "severity": report.severity,
        "description": report.description,
        "status": report.status,
        "evidence_path": report.evidence_path,
        "evidence_url": f"/api/user/evidence/{report.evidence_path}" if report.evidence_path else None,
        "created_at": report.created_at.isoformat() if report.created_at else None,
        "updated_at": report.updated_at.isoformat() if report.updated_at else None,
        "decision_notes": report.decision_notes,
        "approved_crime_id": report.approved_crime_id,
    }


def _serialize_notification(notification):
    return {
        "notification_id": notification.notification_id,
        "message": notification.message,
        "created_at": notification.created_at.isoformat() if notification.created_at else None,
        "is_read": notification.is_read,
    }


@user_bp.route("/reports", methods=["POST"])
def submit_report():
    content_type = request.content_type or ""
    form_payload = request.form if "multipart/form-data" in content_type else request.get_json(silent=True) or {}

    try:
        payload = PendingReportCreate(
            user_id=form_payload.get("user_id"),
            type=form_payload.get("type"),
            city=form_payload.get("city"),
            state=form_payload.get("state"),
            date=form_payload.get("date"),
            severity=int(form_payload.get("severity")),
            description=form_payload.get("description"),
            ip_address=form_payload.get("ip_address"),
        )
    except (TypeError, ValueError) as exc:
        return jsonify({"message": f"Invalid report payload: {exc}"}), 400

    evidence_path = None
    if "multipart/form-data" in content_type:
        file = request.files.get("evidence")
        if file and _allowed_file(file.filename):
            filename = secure_filename(file.filename)
            stamp = datetime.utcnow().strftime("%Y%m%d%H%M%S")
            stored_name = f"{stamp}_{filename}"
            full_path = os.path.join(EVIDENCE_UPLOAD_DIR, stored_name)
            file.save(full_path)
            evidence_path = stored_name

    db = next(get_db())
    report = create_pending_report(db, payload, evidence_path=evidence_path)
    return jsonify(_serialize_report(report)), 201


@user_bp.route("/reports/<int:user_id>", methods=["GET"])
def user_reports(user_id):
    db = next(get_db())
    reports = get_user_reports(db, user_id)
    return jsonify([_serialize_report(r) for r in reports])


@user_bp.route("/dashboard/<int:user_id>", methods=["GET"])
def user_dashboard(user_id):
    db = next(get_db())
    stats = get_user_dashboard_stats(db, user_id)
    reports = get_user_reports(db, user_id)[:5]
    notifications = get_notifications(db, user_id)[:5]
    return jsonify({
        "summary": stats,
        "recent_reports": [_serialize_report(r) for r in reports],
        "notifications": [_serialize_notification(n) for n in notifications],
    })


@user_bp.route("/notifications/<int:user_id>", methods=["GET"])
def user_notifications(user_id):
    unread_only = request.args.get("unread") == "true"
    db = next(get_db())
    notifications = get_notifications(db, user_id, unread_only)
    return jsonify([_serialize_notification(n) for n in notifications])


@user_bp.route("/notifications/<int:notification_id>/read", methods=["PATCH"])
def user_notification_read(notification_id):
    db = next(get_db())
    notification = mark_notification_read(db, notification_id)
    if not notification:
        return jsonify({"message": "Notification not found"}), 404
    return jsonify(_serialize_notification(notification))


@user_bp.route("/evidence/<path:filename>", methods=["GET"])
def user_evidence(filename):
    return send_from_directory(EVIDENCE_UPLOAD_DIR, filename, as_attachment=True)

