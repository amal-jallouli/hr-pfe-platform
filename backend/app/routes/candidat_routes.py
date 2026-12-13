import os
import uuid

from flask import Blueprint, jsonify, request, send_file
from flask_jwt_extended import jwt_required

from app.services.extraction.pipeline import extraire_cv
from app.services.email_collector import collecter_cv_depuis_boite_mail
from app.services.elasticsearch_service import (
    indexer_candidat,
    obtenir_candidat,
    lister_candidats,
    rechercher_candidats,
    supprimer_candidat,
)
from app.services.export_service import exporter_candidat_pdf, exporter_candidats_excel

candidat_bp = Blueprint("candidats", __name__)

DOSSIER_UPLOAD = os.path.join(os.path.dirname(__file__), "..", "..", "stockage_cv")


@candidat_bp.get("")
@jwt_required()
def lister():
    return jsonify(lister_candidats())


@candidat_bp.get("/recherche")
@jwt_required()
def rechercher():
    competence = request.args.get("competence")
    ville = request.args.get("ville")
    langue = request.args.get("langue")
    return jsonify(rechercher_candidats(competence, ville, langue))


@candidat_bp.get("/<candidat_id>")
@jwt_required()
def detail(candidat_id):
    candidat = obtenir_candidat(candidat_id)
    if not candidat:
        return jsonify({"erreur": "Candidat introuvable"}), 404
    return jsonify(candidat)

@candidat_bp.delete("/<candidat_id>")
@jwt_required()
def supprimer(candidat_id):
    if not obtenir_candidat(candidat_id):
        return jsonify({"erreur": "Candidat introuvable"}), 404
    supprimer_candidat(candidat_id)
    return "", 204

@candidat_bp.post("/upload")
@jwt_required()
def upload_cv():
    """Upload manuel d'un CV (en plus de la collecte automatique par email)."""
    if "fichier" not in request.files:
        return jsonify({"erreur": "Aucun fichier fourni"}), 400

    fichier = request.files["fichier"]
    os.makedirs(DOSSIER_UPLOAD, exist_ok=True)
    chemin = os.path.join(DOSSIER_UPLOAD, fichier.filename)
    fichier.save(chemin)

    donnees_extraites = extraire_cv(chemin)
    candidat_id, est_mise_a_jour = indexer_candidat(str(uuid.uuid4()), donnees_extraites)

    return jsonify({"id": candidat_id, "mise_a_jour": est_mise_a_jour, **donnees_extraites}), 201


@candidat_bp.post("/collecter-email")
@jwt_required()
def collecter_email():
    """Se connecte a la boite mail dediee aux candidatures PFE, recupere les CV
    en piece jointe non lus, les fait passer par le pipeline d'extraction et les
    indexe (avec deduplication par email)."""
    try:
        chemins_cv = collecter_cv_depuis_boite_mail()
    except Exception as exc:  # noqa: BLE001
        return jsonify({"erreur": f"Connexion a la boite mail impossible: {exc}"}), 502

    resultats = []
    for chemin in chemins_cv:
        try:
            donnees_extraites = extraire_cv(chemin)
            candidat_id, est_mise_a_jour = indexer_candidat(str(uuid.uuid4()), donnees_extraites)
            resultats.append({"fichier": os.path.basename(chemin), "id": candidat_id, "mise_a_jour": est_mise_a_jour})
        except Exception as exc:  # noqa: BLE001
            resultats.append({"fichier": os.path.basename(chemin), "erreur": str(exc)})

    return jsonify({"nombre_cv_traites": len(resultats), "resultats": resultats})


@candidat_bp.get("/<candidat_id>/export/pdf")
@jwt_required()
def export_pdf(candidat_id):
    candidat = obtenir_candidat(candidat_id)
    if not candidat:
        return jsonify({"erreur": "Candidat introuvable"}), 404
    buffer = exporter_candidat_pdf(candidat)
    return send_file(buffer, mimetype="application/pdf", as_attachment=True, download_name=f"{candidat_id}.pdf")


@candidat_bp.get("/export/excel")
@jwt_required()
def export_excel_global():
    candidats = lister_candidats()
    buffer = exporter_candidats_excel(candidats)
    return send_file(
        buffer,
        mimetype="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
        as_attachment=True,
        download_name="candidats.xlsx",
    )
