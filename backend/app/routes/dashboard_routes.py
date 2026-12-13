from collections import Counter

from flask import Blueprint, jsonify
from flask_jwt_extended import jwt_required

from app.services.elasticsearch_service import lister_candidats

dashboard_bp = Blueprint("dashboard", __name__)


@dashboard_bp.get("/kpis")
@jwt_required()
def kpis():
    candidats = lister_candidats()

    competences = Counter()
    villes = Counter()
    langues = Counter()
    ecoles = Counter()
    par_mois = Counter()
    par_source = Counter()

    for c in candidats:
        competences.update(c.get("competences_techniques", []))
        langues.update(c.get("langues", []))
        ville = c.get("informations_personnelles", {}).get("ville")
        if ville:
            villes[ville] += 1
        for f in c.get("formation", []):
            if f.get("ecole"):
                ecoles[f["ecole"]] += 1

        date_reception = c.get("date_reception")
        if date_reception:
            par_mois[date_reception[:7]] += 1  # "YYYY-MM"

        source = c.get("_meta", {}).get("source")
        if source:
            par_source[source] += 1

    total_extractions = sum(par_source.values())
    taux_succes_pipeline = {
        source: round(count / total_extractions * 100, 1) for source, count in par_source.items()
    } if total_extractions else {}

    return jsonify({
        "total_candidats": len(candidats),
        "top_competences": competences.most_common(10),
        "repartition_villes": villes.most_common(10),
        "repartition_langues": langues.most_common(10),
        "top_etablissements": ecoles.most_common(10),
        "evolution_temporelle": sorted(par_mois.items()),
        "taux_succes_pipeline": taux_succes_pipeline,
    })
