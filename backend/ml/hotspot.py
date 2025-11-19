import pandas as pd
from sqlalchemy.orm import Session
from models import Crime, Forecast
from datetime import datetime
from sqlalchemy import func


def generate_forecast(db: Session):
    crimes = db.query(Crime).all()

    df = pd.DataFrame([{
        "city": c.city,
        "state": c.state,
        "severity": c.severity
    } for c in crimes])

    if df.empty:
        return {"message": "No data"}

    # Mean severity per city/state
    grouped = df.groupby(["city", "state"]).severity.mean().reset_index()
    grouped["risk_score"] = grouped["severity"] / grouped["severity"].max()
    grouped["label"] = grouped["risk_score"].apply(
        lambda x: "HIGH" if x > 0.6 else "MEDIUM" if x > 0.3 else "LOW"
    )

    # Clear old data
    db.query(Forecast).delete()

    # Insert NEW forecast rows
    for _, row in grouped.iterrows():
        db.add(Forecast(
            city=row["city"],
            state=row["state"],
            month=datetime.now().strftime("%Y-%m"),
            risk_score=float(row["risk_score"]),
            label=row["label"],
            created_at=func.now()          # ✅ IMPORTANT FIX
        ))

    db.commit()
    return {"message": "Forecast generated"}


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


def create_forecast(db: Session, data):
    forecast = Forecast(**data.dict(), created_at=func.now())  # ensure proper timestamp
    db.add(forecast)
    db.commit()
    db.refresh(forecast)
    return forecast


def get_high_risk_areas(db: Session, threshold: float = 0.6):
    return db.query(Forecast).filter(Forecast.risk_score > threshold).all()
