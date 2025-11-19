from flask import Blueprint, request, jsonify
from sqlalchemy.orm import Session
from database import get_db
from crud import create_victim, get_victims, get_victim, update_victim, delete_victim
from schemas import VictimCreate

victims_bp = Blueprint('victims', __name__)

@victims_bp.route('/', methods=['POST'])
def create_victim_endpoint():
    data = request.get_json()
    victim_data = VictimCreate(**data)
    db = next(get_db())
    victim = create_victim(db, victim_data)
    return jsonify({"victim_id": victim.victim_id, "name": victim.name, "age": victim.age, "gender": victim.gender, "address": victim.address}), 201

@victims_bp.route('/', methods=['GET'])
def get_victims_endpoint():
    db = next(get_db())
    victims = get_victims(db)
    return jsonify([{"victim_id": v.victim_id, "name": v.name, "age": v.age, "gender": v.gender, "address": v.address} for v in victims])

@victims_bp.route('/<int:victim_id>', methods=['GET'])
def get_victim_endpoint(victim_id):
    db = next(get_db())
    victim = get_victim(db, victim_id)
    if victim:
        return jsonify({"victim_id": victim.victim_id, "name": victim.name, "age": victim.age, "gender": victim.gender, "address": victim.address})
    return jsonify({"message": "Victim not found"}), 404

@victims_bp.route('/<int:victim_id>', methods=['PUT'])
def update_victim_endpoint(victim_id):
    data = request.get_json()
    victim_data = VictimCreate(**data)
    db = next(get_db())
    victim = update_victim(db, victim_id, victim_data)
    if victim:
        return jsonify({"victim_id": victim.victim_id, "name": victim.name, "age": victim.age, "gender": victim.gender, "address": victim.address})
    return jsonify({"message": "Victim not found"}), 404

@victims_bp.route('/<int:victim_id>', methods=['DELETE'])
def delete_victim_endpoint(victim_id):
    db = next(get_db())
    victim = delete_victim(db, victim_id)
    if victim:
        return jsonify({"message": "Victim deleted"})
    return jsonify({"message": "Victim not found"}), 404
