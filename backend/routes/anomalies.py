from flask import Blueprint, request, jsonify
from sqlalchemy.orm import Session
from database import get_db
from crud import create_anomaly, get_anomalies, get_anomaly, update_anomaly, delete_anomaly
from schemas import AnomalyCreate
from ml.anomaly import generate_anomalies, get_anomalies_with_crime_details

anomalies_bp = Blueprint('anomalies', __name__)

@anomalies_bp.route('/run', methods=['POST'])
def run_anomaly_detection():
    db = next(get_db())
    result = generate_anomalies(db, None)
    return jsonify(result)

@anomalies_bp.route('/', methods=['GET'])
def get_anomalies_endpoint():
    db = next(get_db())
    anomalies = get_anomalies_with_crime_details(db)
    return jsonify(anomalies)

@anomalies_bp.route('/', methods=['POST'])
def create_anomaly_endpoint():
    data = request.get_json()
    anomaly_data = AnomalyCreate(**data)
    db = next(get_db())
    anomaly = create_anomaly(db, anomaly_data)
    return jsonify({
        "anomaly_id": anomaly.id,
        "crime_id": anomaly.crime_id,
        "date": str(anomaly.date),
        "city": anomaly.city,
        "state": anomaly.state,
        "crime_type": anomaly.type,
        "iso_score": anomaly.iso_score,
        "iso_flag": anomaly.iso_flag,
        "lof_score": anomaly.lof_score,
        "lof_flag": anomaly.lof_flag,
        "is_anomaly": anomaly.is_anomaly,
        "detected_at": anomaly.detected_at.isoformat() if anomaly.detected_at else None
    }), 201

@anomalies_bp.route('/<int:anomaly_id>', methods=['GET'])
def get_anomaly_endpoint(anomaly_id):
    db = next(get_db())
    anomaly = get_anomaly(db, anomaly_id)
    if anomaly:
        return jsonify({
            "anomaly_id": anomaly.id,
            "crime_id": anomaly.crime_id,
            "date": str(anomaly.date),
            "city": anomaly.city,
            "state": anomaly.state,
            "crime_type": anomaly.type,
            "iso_score": anomaly.iso_score,
            "iso_flag": anomaly.iso_flag,
            "lof_score": anomaly.lof_score,
            "lof_flag": anomaly.lof_flag,
            "is_anomaly": anomaly.is_anomaly,
            "detected_at": anomaly.detected_at.isoformat() if anomaly.detected_at else None
        })
    return jsonify({"message": "Anomaly not found"}), 404

@anomalies_bp.route('/<int:anomaly_id>', methods=['PUT'])
def update_anomaly_endpoint(anomaly_id):
    data = request.get_json()
    anomaly_data = AnomalyCreate(**data)
    db = next(get_db())
    anomaly = update_anomaly(db, anomaly_id, anomaly_data)
    if anomaly:
        return jsonify({
            "anomaly_id": anomaly.id,
            "crime_id": anomaly.crime_id,
            "date": str(anomaly.date),
            "city": anomaly.city,
            "state": anomaly.state,
            "crime_type": anomaly.type,
            "iso_score": anomaly.iso_score,
            "iso_flag": anomaly.iso_flag,
            "lof_score": anomaly.lof_score,
            "lof_flag": anomaly.lof_flag,
            "is_anomaly": anomaly.is_anomaly,
            "detected_at": anomaly.detected_at.isoformat() if anomaly.detected_at else None
        })
    return jsonify({"message": "Anomaly not found"}), 404

@anomalies_bp.route('/<int:anomaly_id>', methods=['DELETE'])
def delete_anomaly_endpoint(anomaly_id):
    db = next(get_db())
    anomaly = delete_anomaly(db, anomaly_id)
    if anomaly:
        return jsonify({"message": "Anomaly deleted"})
    return jsonify({"message": "Anomaly not found"}), 404
