import os
from datetime import datetime

from flask import Blueprint, jsonify, request, send_from_directory
from werkzeug.utils import secure_filename

from config import ALLOWED_EVIDENCE_EXTENSIONS, EVIDENCE_UPLOAD_DIR
from crud import (
    approve_pending_report,
    create_notification,
    create_pending_report,
    get_pending_reports,
    reject_pending_report,
)
from database import get_db
from schemas import PendingDecision, PendingReportCreate

reports_bp = Blueprint("reports", __name__)


def _allowed_file(filename: str) -> bool:
    return "." in filename and filename.rsplit(".", 1)[1].lower() in ALLOWED_EVIDENCE_EXTENSIONS


def _serialize_crime(crime):
    if not crime:
        return None
    return {
        "crime_id": crime.crime_id,
        "type": crime.type,
        "city": crime.city,
        "state": crime.state,
        "date": crime.date.isoformat() if crime.date else None,
        "severity": crime.severity,
        "description": crime.description,
        "ip_address": crime.ip_address,
    }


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
        "evidence_url": f"/api/reports/evidence/{report.evidence_path}" if report.evidence_path else None,
        "created_at": report.created_at.isoformat() if report.created_at else None,
        "updated_at": report.updated_at.isoformat() if report.updated_at else None,
        "reviewed_by": report.reviewed_by,
        "reviewed_at": report.reviewed_at.isoformat() if report.reviewed_at else None,
        "decision_notes": report.decision_notes,
        "approved_crime_id": report.approved_crime_id,
    }


def _extract_payload():
    content_type = request.content_type or ""
    is_form = "multipart/form-data" in content_type
    form_payload = request.form if is_form else request.get_json(silent=True) or {}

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
        raise ValueError(f"Invalid report payload: {exc}") from exc

    evidence_path = None
    if is_form:
        file = request.files.get("evidence")
        if file and _allowed_file(file.filename):
            filename = secure_filename(file.filename)
            stamp = datetime.utcnow().strftime("%Y%m%d%H%M%S")
            stored_name = f"{stamp}_{filename}"
            os.makedirs(EVIDENCE_UPLOAD_DIR, exist_ok=True)
            file.save(os.path.join(EVIDENCE_UPLOAD_DIR, stored_name))
            evidence_path = stored_name

    return payload, evidence_path


@reports_bp.route("", methods=["POST"])
def submit_report():
    try:
        payload, evidence_path = _extract_payload()
    except ValueError as exc:
        return jsonify({"message": str(exc)}), 400

    db = next(get_db())
    report = create_pending_report(db, payload, evidence_path=evidence_path)
    return jsonify(_serialize_report(report)), 201


@reports_bp.route("/pending", methods=["GET"])
def list_pending_reports():
    status = request.args.get("status")
    db = next(get_db())
    reports = get_pending_reports(db, status)
    return jsonify([_serialize_report(r) for r in reports])


@reports_bp.route("/<int:report_id>/approve", methods=["POST"])
def approve_report(report_id):
    payload = request.get_json(silent=True) or {}
    decision = PendingDecision(**payload) if payload else PendingDecision()

    db = next(get_db())
    report, crime = approve_pending_report(db, report_id, decision.reviewer, decision.notes)
    if not report:
        return jsonify({"message": "Report not found"}), 404

    if report.user_id:
        create_notification(db, report.user_id, f"Your report #{report.report_id} was approved by {decision.reviewer or 'admin'}.")

    return jsonify({"report": _serialize_report(report), "crime": _serialize_crime(crime)})


@reports_bp.route("/<int:report_id>/reject", methods=["POST"])
def reject_report(report_id):
    payload = request.get_json(silent=True) or {}
    decision = PendingDecision(**payload) if payload else PendingDecision()

    db = next(get_db())
    report = reject_pending_report(db, report_id, decision.reviewer, decision.notes)
    if not report:
        return jsonify({"message": "Report not found"}), 404

    if report.user_id:
        create_notification(db, report.user_id, f"Your report #{report.report_id} was rejected by {decision.reviewer or 'admin'}.")

    return jsonify(_serialize_report(report))


@reports_bp.route("/evidence/<path:filename>", methods=["GET"])
def download_evidence(filename):
    return send_from_directory(EVIDENCE_UPLOAD_DIR, filename, as_attachment=True)

