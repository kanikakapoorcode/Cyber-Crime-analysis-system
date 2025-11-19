from flask import Blueprint, request, jsonify
from sqlalchemy.orm import Session
from database import get_db
from crud import create_evidence, get_evidences, get_evidence, update_evidence, delete_evidence
from schemas import EvidenceCreate

evidence_bp = Blueprint('evidence', __name__)

@evidence_bp.route('/', methods=['POST'])
def create_evidence_endpoint():
    data = request.get_json()
    evidence_data = EvidenceCreate(**data)
    db = next(get_db())
    evidence = create_evidence(db, evidence_data)
    return jsonify({"evidence_id": evidence.evidence_id, "crime_id": evidence.crime_id, "type": evidence.type, "description": evidence.description, "file_path": evidence.file_path}), 201

@evidence_bp.route('/', methods=['GET'])
def get_evidences_endpoint():
    db = next(get_db())
    evidences = get_evidences(db)
    return jsonify([{"evidence_id": e.evidence_id, "crime_id": e.crime_id, "type": e.type, "description": e.description, "file_path": e.file_path} for e in evidences])

@evidence_bp.route('/<int:evidence_id>', methods=['GET'])
def get_evidence_endpoint(evidence_id):
    db = next(get_db())
    evidence = get_evidence(db, evidence_id)
    if evidence:
        return jsonify({"evidence_id": evidence.evidence_id, "crime_id": evidence.crime_id, "type": evidence.type, "description": evidence.description, "file_path": evidence.file_path})
    return jsonify({"message": "Evidence not found"}), 404

@evidence_bp.route('/<int:evidence_id>', methods=['PUT'])
def update_evidence_endpoint(evidence_id):
    data = request.get_json()
    evidence_data = EvidenceCreate(**data)
    db = next(get_db())
    evidence = update_evidence(db, evidence_id, evidence_data)
    if evidence:
        return jsonify({"evidence_id": evidence.evidence_id, "crime_id": evidence.crime_id, "type": evidence.type, "description": evidence.description, "file_path": evidence.file_path})
    return jsonify({"message": "Evidence not found"}), 404

@evidence_bp.route('/<int:evidence_id>', methods=['DELETE'])
def delete_evidence_endpoint(evidence_id):
    db = next(get_db())
    evidence = delete_evidence(db, evidence_id)
    if evidence:
        return jsonify({"message": "Evidence deleted"})
    return jsonify({"message": "Evidence not found"}), 404
