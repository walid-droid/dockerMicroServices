from flask import Blueprint, jsonify, request

from backend import data


api = Blueprint("api", __name__)


def token_response(user, status=200):
	token = data.create_access_token(user["user_id"])
	return jsonify({"access_token": token, "token_type": "Bearer", "user": user}), status


@api.post("/register")
def register():
	body = request.get_json(silent=True) or {}
	user_name = body.get("user_name", "")
	email = body.get("email", "")
	password = body.get("password", "")
	if not isinstance(user_name, str) or not isinstance(email, str) or not isinstance(password, str):
		return jsonify({"error": "user_name, email, and password must be strings"}), 400
	if not email.strip() or not password:
		return jsonify({"error": "email and password are required"}), 400

	if not data.JWT_SECRET:
		return jsonify({"error": "JWT_SECRET is not configured"}), 503
	user = data.create_user(user_name, email, password)
	if user is None:
		return jsonify({"error": "email is already registered"}), 409
	return token_response(user, 201)


@api.post("/login")
def login():
	body = request.get_json(silent=True) or {}
	email = body.get("email", "")
	password = body.get("password", "")
	if not isinstance(email, str) or not isinstance(password, str):
		return jsonify({"error": "email and password must be strings"}), 400

	user = data.authenticate_user(email, password)
	if user is None:
		return jsonify({"error": "invalid email or password"}), 401
	if not data.JWT_SECRET:
		return jsonify({"error": "JWT_SECRET is not configured"}), 503
	return token_response(user)
