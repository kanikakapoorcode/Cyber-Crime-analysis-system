from flask import Blueprint, request, jsonify
from sqlalchemy.orm import Session
from database import get_db
from crud import create_crime, get_crimes, get_crime, update_crime, delete_crime
from schemas import CrimeCreate
from datetime import datetime

crimes_bp = Blueprint('crimes', __name__)

def _parse_date(date_str):
    try:
        return datetime.strptime(date_str, "%Y-%m-%d").date()
    except:
        return None

@crimes_bp.route('', methods=['POST'])  # FIX: removed the trailing slash
def create_crime_endpoint():
    data = request.get_json()

    # FIX: convert date string → Python date object
    if "date" in data:
        data["date"] = _parse_date(data["date"])

    crime_data = CrimeCreate(**data)
    db = next(get_db())
    crime = create_crime(db, crime_data)

    return jsonify({
        "crime_id": crime.crime_id,
        "type": crime.type,
        "city": crime.city,
        "state": crime.state,
        "date": str(crime.date),
        "severity": crime.severity,
        "description": crime.description,
        "ip_address": crime.ip_address
    }), 201


@crimes_bp.route('', methods=['GET'], strict_slashes=False)
def get_crimes_endpoint():
    db = next(get_db())
    crimes = get_crimes(db)
    return jsonify([
        {
            "crime_id": c.crime_id,
            "type": c.type,
            "city": c.city,
            "state": c.state,
            "date": str(c.date),
            "severity": c.severity,
            "description": c.description,
            "ip_address": c.ip_address
        }
        for c in crimes
    ])


@crimes_bp.route('/<int:crime_id>', methods=['GET'])
def get_crime_endpoint(crime_id):
    db = next(get_db())
    crime = get_crime(db, crime_id)
    if crime:
        return jsonify({
            "crime_id": crime.crime_id,
            "type": crime.type,
            "city": crime.city,
            "state": crime.state,
            "date": str(crime.date),
            "severity": crime.severity,
            "description": crime.description,
            "ip_address": crime.ip_address
        })
    return jsonify({"message": "Crime not found"}), 404


@crimes_bp.route('/<int:crime_id>', methods=['PUT'])
def update_crime_endpoint(crime_id):
    data = request.get_json()

    if "date" in data:
        data["date"] = _parse_date(data["date"])

    crime_data = CrimeCreate(**data)
    db = next(get_db())
    crime = update_crime(db, crime_id, crime_data)
    if crime:
        return jsonify({
            "crime_id": crime.crime_id,
            "type": crime.type,
            "city": crime.city,
            "state": crime.state,
            "date": str(crime.date),
            "severity": crime.severity,
            "description": crime.description,
            "ip_address": crime.ip_address
        })
    return jsonify({"message": "Crime not found"}), 404


@crimes_bp.route('/<int:crime_id>', methods=['DELETE'])
def delete_crime_endpoint(crime_id):
    db = next(get_db())
    crime = delete_crime(db, crime_id)
    if crime:
        return jsonify({"message": "Crime deleted"})
    return jsonify({"message": "Crime not found"}), 404
