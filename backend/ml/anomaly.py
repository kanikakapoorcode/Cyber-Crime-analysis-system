import pandas as pd
import numpy as np
from sklearn.ensemble import IsolationForest
from sklearn.neighbors import LocalOutlierFactor
from sqlalchemy.orm import Session, joinedload
from models import Crime, Anomaly
from datetime import datetime, date


# ---------------------------------------------------
# 🔥 MAIN ANOMALY DETECTION FUNCTION
# ---------------------------------------------------
def generate_anomalies(db: Session, data=None):

    # ----------------------------
    # 1. Load crime data
    # ----------------------------
    crimes = db.query(Crime).all()
    if len(crimes) < 10:
        return {"message": "Not enough data"}

    df = pd.DataFrame([{
        "crime_id": c.crime_id,
        "severity": c.severity,
        "date": c.date,
        "city": c.city,
        "state": c.state,
        "type": c.type
    } for c in crimes])

    # ----------------------------
    # 2. Encode categorical features
    # ----------------------------
    df["city_code"] = df["city"].astype("category").cat.codes
    df["state_code"] = df["state"].astype("category").cat.codes
    df["type_code"] = df["type"].astype("category").cat.codes

    # Feature matrix for ML models
    features = df[["severity", "city_code", "state_code", "type_code"]]

    # ----------------------------
    # 3. Isolation Forest
    # ----------------------------
    iso = IsolationForest(contamination=0.12, random_state=42)
    iso_pred = iso.fit_predict(features)

    df["iso_flag"] = (iso_pred == -1)
    df["iso_score"] = iso_pred  # -1 anomaly, +1 normal

    # ----------------------------
    # 4. Local Outlier Factor
    # ----------------------------
    lof = LocalOutlierFactor(contamination=0.12)
    lof_pred = lof.fit_predict(features)

    df["lof_flag"] = (lof_pred == -1)
    df["lof_score"] = lof_pred

    # ----------------------------
    # 5. Final label
    # ----------------------------
    df["is_anomaly"] = df["iso_flag"] | df["lof_flag"]

    # ----------------------------
    # 6. Clear table + Insert results
    # ----------------------------
    db.query(Anomaly).delete()

    for _, row in df.iterrows():

        # Ensure 'date' is Python date
        date_value = row["date"]
        if isinstance(date_value, pd.Timestamp):
            date_value = date_value.date()

        anomaly = Anomaly(
            crime_id=row["crime_id"],
            date=date_value,
            city=row["city"],
            state=row["state"],
            type=row["type"],
            iso_score=float(row["iso_score"]),
            iso_flag=bool(row["iso_flag"]),
            lof_score=float(row["lof_score"]),
            lof_flag=bool(row["lof_flag"]),
            is_anomaly=bool(row["is_anomaly"]),
            detected_at=datetime.utcnow()  # Proper timestamp for PostgreSQL
        )

        db.add(anomaly)

    db.commit()

    return {"message": "Anomalies generated", "count": len(df)}


# ---------------------------------------------------
# 🔍 GETTERS
# ---------------------------------------------------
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
        for key, value in data.dict().items():
            setattr(anomaly, key, value)
        db.commit()
        db.refresh(anomaly)
    return anomaly


def create_anomaly(db: Session, data):
    anomaly = Anomaly(**data.dict())
    db.add(anomaly)
    db.commit()
    db.refresh(anomaly)
    return anomaly


def get_anomalies_by_crime(db: Session, crime_id: int):
    return db.query(Anomaly).filter(Anomaly.crime_id == crime_id).all()


def get_anomalies_by_status(db: Session, is_anomaly: bool):
    return db.query(Anomaly).filter(Anomaly.is_anomaly == is_anomaly).all()


def get_anomalies_by_score_threshold(db: Session, threshold: float):
    return db.query(Anomaly).filter(Anomaly.iso_score <= threshold).all()


def get_anomalies_with_crime_details(db: Session):
    anomalies = (
        db.query(Anomaly)
        .outerjoin(Crime, Anomaly.crime_id == Crime.crime_id)
        .options(joinedload(Anomaly.crime))
        .all()
    )
    return [{
        "anomaly_id": a.id,
        "crime_id": a.crime_id,
        "crime_type": a.type or (a.crime.type if a.crime else None),
        "crime_severity": a.crime.severity if a.crime else None,
        "date": str(a.date),
        "city": a.city or (a.crime.city if a.crime else None),
        "state": a.state or (a.crime.state if a.crime else None),
        "iso_score": a.iso_score,
        "iso_flag": a.iso_flag,
        "lof_score": a.lof_score,
        "lof_flag": a.lof_flag,
        "is_anomaly": a.is_anomaly,
        "detected_at": a.detected_at.isoformat() if a.detected_at else None
    } for a in anomalies]
