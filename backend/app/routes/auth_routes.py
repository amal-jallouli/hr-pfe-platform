from flask import Blueprint, jsonify, request
from flask_jwt_extended import create_access_token, jwt_required

from app.extensions import db
from app.models.user import User
from app.utils.auth_decorators import role_required

auth_bp = Blueprint("auth", __name__)


@auth_bp.post("/login")
def login():
    data = request.get_json()
    user = User.query.filter_by(email=data.get("email")).first()

    if not user or not user.check_password(data.get("password", "")):
        return jsonify({"erreur": "Identifiants invalides"}), 401
    if not user.actif:
        return jsonify({"erreur": "Compte desactive"}), 403

    token = create_access_token(identity=str(user.id), additional_claims={"role": user.role})
    return jsonify({"access_token": token, "user": user.to_dict()})


@auth_bp.get("/users")
@role_required("admin")
def lister_users():
    return jsonify([u.to_dict() for u in User.query.all()])


@auth_bp.post("/users")
@role_required("admin")
def creer_user():
    data = request.get_json()
    user = User(nom=data["nom"], email=data["email"], role=data.get("role", "rh"))
    user.set_password(data["password"])
    db.session.add(user)
    db.session.commit()
    return jsonify(user.to_dict()), 201


@auth_bp.put("/users/<int:user_id>")
@role_required("admin")
def modifier_user(user_id):
    user = User.query.get_or_404(user_id)
    data = request.get_json()
    user.nom = data.get("nom", user.nom)
    user.role = data.get("role", user.role)
    user.actif = data.get("actif", user.actif)
    db.session.commit()
    return jsonify(user.to_dict())


@auth_bp.delete("/users/<int:user_id>")
@role_required("admin")
def supprimer_user(user_id):
    user = User.query.get_or_404(user_id)
    db.session.delete(user)
    db.session.commit()
    return "", 204