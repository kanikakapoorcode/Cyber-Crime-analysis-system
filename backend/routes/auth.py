from flask import Blueprint, request, jsonify
from sqlalchemy.orm import Session
from database import get_db
from crud import create_user, authenticate_user
from schemas import UserCreate
from flask_jwt_extended import create_access_token

auth_bp = Blueprint('auth', __name__)

@auth_bp.route('/register', methods=['POST'])
def register():
    data = request.get_json()
    user_data = UserCreate(**data)
    db = next(get_db())
    user = create_user(db, user_data)
    return jsonify({"message": "User created", "user": {"id": user.id, "username": user.username, "email": user.email}}), 201

@auth_bp.route('/login', methods=['POST'])
def login():
    data = request.get_json()
    username = data.get('username')
    password = data.get('password')
    db = next(get_db())
    user = authenticate_user(db, username, password)
    if user:
        access_token = create_access_token(identity=user.username)
        return jsonify(access_token=access_token), 200
    return jsonify({"message": "Invalid credentials"}), 401
