from flask import Blueprint, jsonify
from flask_jwt_extended import jwt_required

from app.models.sujet_pfe import SujetPFE
from app.services.matching_service import matcher_sujet_avec_candidats

matching_bp = Blueprint("matching", __name__)


@matching_bp.get("/sujet/<int:sujet_id>")
@jwt_required()
def matcher(sujet_id):
    sujet = SujetPFE.query.get_or_404(sujet_id)
    resultats = matcher_sujet_avec_candidats(sujet.to_dict())
    if not resultats:
        return jsonify({"message": "Aucun candidat compatible trouve", "resultats": []})
    return jsonify({"resultats": resultats})
