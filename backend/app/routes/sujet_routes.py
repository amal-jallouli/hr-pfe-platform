from flask import Blueprint, jsonify, request
from flask_jwt_extended import jwt_required

from app.extensions import db
from app.models.sujet_pfe import SujetPFE
from app.services.sujet_ai_service import generer_sujet_pfe

sujet_bp = Blueprint("sujets", __name__)


@sujet_bp.get("")
@jwt_required()
def lister():
    return jsonify([s.to_dict() for s in SujetPFE.query.all()])


@sujet_bp.post("")
@jwt_required()
def creer():
    """Creation manuelle (le titre/description sont deja rediges par le RH)."""
    data = request.get_json()
    sujet = SujetPFE(
        titre=data["titre"],
        description=data["description"],
        niveau=data.get("niveau"),
        site=data.get("site"),
        duree=data.get("duree"),
        nombre_stagiaires=data.get("nombre_stagiaires", 1),
        competences_requises=",".join(data.get("competences_requises", [])),
    )
    db.session.add(sujet)
    db.session.commit()
    return jsonify(sujet.to_dict()), 201


@sujet_bp.post("/generer-brouillon")
@jwt_required()
def generer_brouillon():
    """Genere un brouillon de sujet PFE via LLM a partir de notes en vrac du RH.
    Le resultat est renvoye pour relecture/edition, PAS enregistre directement."""
    notes = request.get_json().get("notes", "")
    if not notes.strip():
        return jsonify({"erreur": "Notes vides"}), 400
    return jsonify(generer_sujet_pfe(notes))


@sujet_bp.put("/<int:sujet_id>")
@jwt_required()
def modifier(sujet_id):
    sujet = SujetPFE.query.get_or_404(sujet_id)
    data = request.get_json()
    sujet.titre = data.get("titre", sujet.titre)
    sujet.description = data.get("description", sujet.description)
    sujet.niveau = data.get("niveau", sujet.niveau)
    sujet.site = data.get("site", sujet.site)
    sujet.duree = data.get("duree", sujet.duree)
    sujet.nombre_stagiaires = data.get("nombre_stagiaires", sujet.nombre_stagiaires)
    if "competences_requises" in data:
        sujet.competences_requises = ",".join(data["competences_requises"])
    db.session.commit()
    return jsonify(sujet.to_dict())


@sujet_bp.delete("/<int:sujet_id>")
@jwt_required()
def supprimer(sujet_id):
    sujet = SujetPFE.query.get_or_404(sujet_id)
    db.session.delete(sujet)
    db.session.commit()
    return "", 204
