from flask import Blueprint, request, jsonify
from sqlalchemy.orm import Session
from database import get_db
from crud import create_suspect, get_suspects, get_suspect, update_suspect, delete_suspect
from schemas import SuspectCreate

suspects_bp = Blueprint('suspects', __name__)

@suspects_bp.route('/', methods=['POST'])
def create_suspect_endpoint():
    data = request.get_json()
    suspect_data = SuspectCreate(**data)
    db = next(get_db())
    suspect = create_suspect(db, suspect_data)
    return jsonify({"suspect_id": suspect.suspect_id, "name": suspect.name, "age": suspect.age, "gender": suspect.gender, "address": suspect.address, "criminal_history": suspect.criminal_history}), 201

@suspects_bp.route('/', methods=['GET'])
def get_suspects_endpoint():
    db = next(get_db())
    suspects = get_suspects(db)
    return jsonify([{"suspect_id": s.suspect_id, "name": s.name, "age": s.age, "gender": s.gender, "address": s.address, "criminal_history": s.criminal_history} for s in suspects])

@suspects_bp.route('/<int:suspect_id>', methods=['GET'])
def get_suspect_endpoint(suspect_id):
    db = next(get_db())
    suspect = get_suspect(db, suspect_id)
    if suspect:
        return jsonify({"suspect_id": suspect.suspect_id, "name": suspect.name, "age": suspect.age, "gender": suspect.gender, "address": suspect.address, "criminal_history": suspect.criminal_history})
    return jsonify({"message": "Suspect not found"}), 404

@suspects_bp.route('/<int:suspect_id>', methods=['PUT'])
def update_suspect_endpoint(suspect_id):
    data = request.get_json()
    suspect_data = SuspectCreate(**data)
    db = next(get_db())
    suspect = update_suspect(db, suspect_id, suspect_data)
    if suspect:
        return jsonify({"suspect_id": suspect.suspect_id, "name": suspect.name, "age": suspect.age, "gender": suspect.gender, "address": suspect.address, "criminal_history": suspect.criminal_history})
    return jsonify({"message": "Suspect not found"}), 404

@suspects_bp.route('/<int:suspect_id>', methods=['DELETE'])
def delete_suspect_endpoint(suspect_id):
    db = next(get_db())
    suspect = delete_suspect(db, suspect_id)
    if suspect:
        return jsonify({"message": "Suspect deleted"})
    return jsonify({"message": "Suspect not found"}), 404
