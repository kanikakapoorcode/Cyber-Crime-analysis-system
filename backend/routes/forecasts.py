from flask import Blueprint, request, jsonify
from sqlalchemy.orm import Session
from database import get_db
from crud import create_forecast, get_forecasts, get_forecast, update_forecast, delete_forecast
from schemas import ForecastCreate
from ml.hotspot import generate_forecast

forecasts_bp = Blueprint('forecasts', __name__)

@forecasts_bp.route('/run', methods=['POST'])
def run_forecast_generation():
    db = next(get_db())
    result = generate_forecast(db)
    return jsonify(result)

@forecasts_bp.route('/', methods=['GET'])
def get_forecasts_endpoint():
    db = next(get_db())
    forecasts = get_forecasts(db)
    return jsonify([{
        "id": f.id,
        "city": f.city,
        "state": f.state,
        "month": f.month,
        "risk_score": f.risk_score,
        "label": f.label,
        "created_at": f.created_at.isoformat() if f.created_at else None
    } for f in forecasts])

@forecasts_bp.route('/', methods=['POST'])
def create_forecast_endpoint():
    data = request.get_json()
    forecast_data = ForecastCreate(**data)
    db = next(get_db())
    forecast = create_forecast(db, forecast_data)
    return jsonify({"id": forecast.id, "city": forecast.city, "state": forecast.state, "month": forecast.month, "risk_score": forecast.risk_score, "label": forecast.label}), 201

@forecasts_bp.route('/<int:forecast_id>', methods=['GET'])
def get_forecast_endpoint(forecast_id):
    db = next(get_db())
    forecast = get_forecast(db, forecast_id)
    if forecast:
        return jsonify({"id": forecast.id, "city": forecast.city, "state": forecast.state, "month": forecast.month, "risk_score": forecast.risk_score, "label": forecast.label, "created_at": forecast.created_at.isoformat() if forecast.created_at else None})
    return jsonify({"message": "Forecast not found"}), 404

@forecasts_bp.route('/<int:forecast_id>', methods=['PUT'])
def update_forecast_endpoint(forecast_id):
    data = request.get_json()
    forecast_data = ForecastCreate(**data)
    db = next(get_db())
    forecast = update_forecast(db, forecast_id, forecast_data)
    if forecast:
        return jsonify({"id": forecast.id, "city": forecast.city, "state": forecast.state, "month": forecast.month, "risk_score": forecast.risk_score, "label": forecast.label})
    return jsonify({"message": "Forecast not found"}), 404

@forecasts_bp.route('/<int:forecast_id>', methods=['DELETE'])
def delete_forecast_endpoint(forecast_id):
    db = next(get_db())
    forecast = delete_forecast(db, forecast_id)
    if forecast:
        return jsonify({"message": "Forecast deleted"})
    return jsonify({"message": "Forecast not found"}), 404
