from datetime import datetime, date
from typing import List, Optional

from dateutil import parser
from sqlalchemy.orm import Session
from werkzeug.security import check_password_hash, generate_password_hash

from models import (
    Anomaly,
    Crime,
    Evidence,
    Forecast,
    Notification,
    PendingReport,
    Suspect,
    User,
    Victim,
)


# ------------------------------------------------------------------
# Helpers
# ------------------------------------------------------------------
def _as_date(value) -> Optional[date]:
    if value is None or value == "":
        return None
    if isinstance(value, date):
        return value
    if isinstance(value, datetime):
        return value.date()
    try:
        return parser.parse(value).date()
    except (ValueError, TypeError):
        raise ValueError(f"Unsupported date value: {value}")


def _normalize_ip(ip_value: Optional[str]) -> str:
    if ip_value and ip_value.strip():
        return ip_value.strip()
    return "0.0.0.0"


# ------------------------------------------------------------------
# Auth & Users
# ------------------------------------------------------------------
def create_user(db: Session, data):
    hashed_password = generate_password_hash(data.password)
    user = User(
        username=data.username,
        email=data.email,
        hashed_password=hashed_password,
        role=getattr(data, "role", "USER"),
    )
    db.add(user)
    db.commit()
    db.refresh(user)
    return user


def get_user_by_username(db: Session, username: str):
    return db.query(User).filter(User.username == username).first()


def authenticate_user(db: Session, username: str, password: str):
    user = get_user_by_username(db, username)
    if user and check_password_hash(user.hashed_password, password):
        return user
    return None


def list_users(db: Session):
    return db.query(User).order_by(User.created_at.desc()).all()


def update_user_admin(db: Session, user_id: int, role: Optional[str] = None, is_banned: Optional[bool] = None):
    user = db.query(User).filter(User.id == user_id).first()
    if not user:
        return None
    if role:
        user.role = role
    if is_banned is not None:
        user.is_banned = is_banned
    db.commit()
    db.refresh(user)
    return user


# ------------------------------------------------------------------
# Crime CRUD
# ------------------------------------------------------------------
def create_crime(db: Session, data):
    payload = data.dict()
    payload["date"] = _as_date(payload.get("date")) or datetime.utcnow().date()
    payload["ip_address"] = _normalize_ip(payload.get("ip_address"))
    crime = Crime(**payload)
    db.add(crime)
    db.commit()
    db.refresh(crime)
    return crime


def get_crimes(db: Session):
    return db.query(Crime).all()


def get_crime(db: Session, crime_id: int):
    return db.query(Crime).filter(Crime.crime_id == crime_id).first()


def delete_crime(db: Session, crime_id: int):
    crime = db.query(Crime).filter(Crime.crime_id == crime_id).first()
    if crime:
        db.delete(crime)
        db.commit()
    return crime


def update_crime(db: Session, crime_id: int, data):
    crime = db.query(Crime).filter(Crime.crime_id == crime_id).first()
    if crime:
        payload = data.dict()
        if "date" in payload:
            payload["date"] = _as_date(payload["date"]) or crime.date
        if "ip_address" in payload:
            payload["ip_address"] = _normalize_ip(payload["ip_address"])
        for key, value in payload.items():
            setattr(crime, key, value)
        db.commit()
        db.refresh(crime)
    return crime


# ------------------------------------------------------------------
# Suspects, Victims, Evidence (unchanged)
# ------------------------------------------------------------------
def create_suspect(db: Session, data):
    suspect = Suspect(**data.dict())
    db.add(suspect)
    db.commit()
    db.refresh(suspect)
    return suspect


def get_suspects(db: Session):
    return db.query(Suspect).all()


def get_suspect(db: Session, suspect_id: int):
    return db.query(Suspect).filter(Suspect.suspect_id == suspect_id).first()


def delete_suspect(db: Session, suspect_id: int):
    suspect = db.query(Suspect).filter(Suspect.suspect_id == suspect_id).first()
    if suspect:
        db.delete(suspect)
        db.commit()
    return suspect


def update_suspect(db: Session, suspect_id: int, data):
    suspect = db.query(Suspect).filter(Suspect.suspect_id == suspect_id).first()
    if suspect:
        for key, value in data.dict().items():
            setattr(suspect, key, value)
        db.commit()
        db.refresh(suspect)
    return suspect


def create_victim(db: Session, data):
    victim = Victim(**data.dict())
    db.add(victim)
    db.commit()
    db.refresh(victim)
    return victim


def get_victims(db: Session):
    return db.query(Victim).all()


def get_victim(db: Session, victim_id: int):
    return db.query(Victim).filter(Victim.victim_id == victim_id).first()


def delete_victim(db: Session, victim_id: int):
    victim = db.query(Victim).filter(Victim.victim_id == victim_id).first()
    if victim:
        db.delete(victim)
        db.commit()
    return victim


def update_victim(db: Session, victim_id: int, data):
    victim = db.query(Victim).filter(Victim.victim_id == victim_id).first()
    if victim:
        for key, value in data.dict().items():
            setattr(victim, key, value)
        db.commit()
        db.refresh(victim)
    return victim


def create_evidence(db: Session, data):
    evidence = Evidence(**data.dict())
    db.add(evidence)
    db.commit()
    db.refresh(evidence)
    return evidence


def get_evidences(db: Session):
    return db.query(Evidence).all()


def get_evidence(db: Session, evidence_id: int):
    return db.query(Evidence).filter(Evidence.evidence_id == evidence_id).first()


def delete_evidence(db: Session, evidence_id: int):
    evidence = db.query(Evidence).filter(Evidence.evidence_id == evidence_id).first()
    if evidence:
        db.delete(evidence)
        db.commit()
    return evidence


def update_evidence(db: Session, evidence_id: int, data):
    evidence = db.query(Evidence).filter(Evidence.evidence_id == evidence_id).first()
    if evidence:
        for key, value in data.dict().items():
            setattr(evidence, key, value)
        db.commit()
        db.refresh(evidence)
    return evidence


# ------------------------------------------------------------------
# Anomalies
# ------------------------------------------------------------------
def create_anomaly(db: Session, data):
    payload = data.dict()
    if payload.get("date"):
        payload["date"] = _as_date(payload["date"])
    anomaly = Anomaly(**payload, detected_at=datetime.utcnow())
    db.add(anomaly)
    db.commit()
    db.refresh(anomaly)
    return anomaly


def get_anomalies(db: Session):
    return db.query(Anomaly).all()


def get_anomaly(db: Session, anomaly_id: int):
    return db.query(Anomaly).filter(Anomaly.id == anomaly_id).first()


def delete_anomaly(db: Session, anomaly_id: int):
    anomaly = db.query(Anomaly).filter(Anomaly.id == anomaly_id).first()
    if anomaly:
        db.delete(anomaly)
        db.commit()
    return anomaly


def update_anomaly(db: Session, anomaly_id: int, data):
    anomaly = db.query(Anomaly).filter(Anomaly.id == anomaly_id).first()
    if anomaly:
        payload = data.dict()
        if payload.get("date"):
            payload["date"] = _as_date(payload["date"])
        for key, value in payload.items():
            setattr(anomaly, key, value)
        db.commit()
        db.refresh(anomaly)
    return anomaly


# ------------------------------------------------------------------
# Forecasts
# ------------------------------------------------------------------
def create_forecast(db: Session, data):
    forecast = Forecast(**data.dict())
    db.add(forecast)
    db.commit()
    db.refresh(forecast)
    return forecast


def get_forecasts(db: Session):
    return db.query(Forecast).all()


def get_forecast(db: Session, forecast_id: int):
    return db.query(Forecast).filter(Forecast.id == forecast_id).first()


def delete_forecast(db: Session, forecast_id: int):
    forecast = db.query(Forecast).filter(Forecast.id == forecast_id).first()
    if forecast:
        db.delete(forecast)
        db.commit()
    return forecast


def update_forecast(db: Session, forecast_id: int, data):
    forecast = db.query(Forecast).filter(Forecast.id == forecast_id).first()
    if forecast:
        for key, value in data.dict().items():
            setattr(forecast, key, value)
        db.commit()
        db.refresh(forecast)
    return forecast


# ------------------------------------------------------------------
# Pending Reports & Notifications
# ------------------------------------------------------------------
def create_pending_report(db: Session, data, evidence_path: Optional[str] = None):
    payload = data.dict()
    payload["date"] = _as_date(payload.get("date")) or datetime.utcnow().date()
    payload["ip_address"] = _normalize_ip(payload.get("ip_address"))
    if evidence_path:
        payload["evidence_path"] = evidence_path
    report = PendingReport(**payload)
    db.add(report)
    db.commit()
    db.refresh(report)
    return report


def get_pending_reports(db: Session, status: Optional[str] = None) -> List[PendingReport]:
    query = db.query(PendingReport)
    if status:
        query = query.filter(PendingReport.status == status.upper())
    return query.order_by(PendingReport.created_at.desc()).all()


def get_pending_report(db: Session, report_id: int) -> Optional[PendingReport]:
    return db.query(PendingReport).filter(PendingReport.report_id == report_id).first()


def approve_pending_report(db: Session, report_id: int, reviewer: Optional[str] = None, notes: Optional[str] = None):
    report = get_pending_report(db, report_id)
    if not report:
        return None, None

    if report.status == "APPROVED" and report.approved_crime_id:
        crime = db.query(Crime).filter(Crime.crime_id == report.approved_crime_id).first()
        return report, crime

    crime = Crime(
        type=report.type,
        date=report.date,
        city=report.city,
        state=report.state,
        severity=report.severity,
        description=report.description,
        ip_address=_normalize_ip(report.ip_address),
    )
    db.add(crime)
    db.flush()

    report.status = "APPROVED"
    report.reviewed_by = reviewer
    report.reviewed_at = datetime.utcnow()
    report.decision_notes = notes
    report.approved_crime_id = crime.crime_id

    db.commit()
    db.refresh(report)
    db.refresh(crime)
    return report, crime


def reject_pending_report(db: Session, report_id: int, reviewer: Optional[str] = None, notes: Optional[str] = None):
    report = get_pending_report(db, report_id)
    if not report:
        return None
    report.status = "REJECTED"
    report.reviewed_by = reviewer
    report.reviewed_at = datetime.utcnow()
    report.decision_notes = notes
    db.commit()
    db.refresh(report)
    return report


def get_user_reports(db: Session, user_id: int):
    return (
        db.query(PendingReport)
        .filter(PendingReport.user_id == user_id)
        .order_by(PendingReport.created_at.desc())
        .all()
    )


def get_user_dashboard_stats(db: Session, user_id: int):
    reports = db.query(PendingReport).filter(PendingReport.user_id == user_id).all()
    total = len(reports)
    return {
        "total_reports": total,
        "pending": len([r for r in reports if r.status == "PENDING"]),
        "approved": len([r for r in reports if r.status == "APPROVED"]),
        "rejected": len([r for r in reports if r.status == "REJECTED"]),
    }


def create_notification(db: Session, user_id: int, message: str):
    notification = Notification(user_id=user_id, message=message)
    db.add(notification)
    db.commit()
    db.refresh(notification)
    return notification


def get_notifications(db: Session, user_id: int, unread_only: bool = False):
    query = db.query(Notification).filter(Notification.user_id == user_id)
    if unread_only:
        query = query.filter(Notification.is_read.is_(False))
    return query.order_by(Notification.created_at.desc()).all()


def mark_notification_read(db: Session, notification_id: int):
    notification = db.query(Notification).filter(Notification.notification_id == notification_id).first()
    if not notification:
        return None
    notification.is_read = True
    db.commit()
    db.refresh(notification)
    return notification
