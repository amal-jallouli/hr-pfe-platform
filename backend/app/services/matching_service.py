from sentence_transformers import SentenceTransformer
from sklearn.metrics.pairwise import cosine_similarity

from app.services.elasticsearch_service import lister_candidats

# Modele multilingue leger (gere bien le melange francais/anglais des CV).
# Charge une seule fois en memoire (le premier appel telecharge ~450 Mo,
# les suivants sont instantanes).
_MODELE = None


def _get_modele() -> SentenceTransformer:
    global _MODELE
    if _MODELE is None:
        _MODELE = SentenceTransformer("paraphrase-multilingual-MiniLM-L12-v2")
    return _MODELE


def _profil_candidat_en_texte(candidat: dict) -> str:
    competences = " ".join(candidat.get("competences_techniques", []))
    domaines = " ".join(candidat.get("domaines_competence", []))
    projets = " ".join(
        f"{p.get('titre', '')} {p.get('technologies', '')} {p.get('description', '')}"
        for p in candidat.get("projets", [])
    )
    experiences = " ".join(
        f"{e.get('poste', '')} {e.get('description', '')}" for e in candidat.get("experiences", [])
    )
    formation = " ".join(
        f"{f.get('diplome', '')} {f.get('domaine', '')}" for f in candidat.get("formation", [])
    )
    # Les competences techniques sont repetees pour leur donner plus de poids :
    # c'est le signal le plus fiable et le plus direct de compatibilite technique.
    return f"{competences} {competences} {domaines} {projets} {experiences} {formation}"


def _niveau_actuel(candidat: dict) -> str:
    """Renvoie le diplome le plus recent du candidat (suppose etre en tete de
    liste, comme c'est l'usage standard sur un CV), pour affichage cote RH."""
    formation = candidat.get("formation", [])
    return formation[0].get("diplome", "") if formation else ""


def _sujet_en_texte(sujet: dict) -> str:
    competences = " ".join(sujet.get("competences_requises", []))
    return f"{sujet.get('titre', '')} {sujet.get('description', '')} {competences}"


def matcher_sujet_avec_candidats(sujet: dict, top_n: int = 20) -> list[dict]:
    """Calcule un score de compatibilite entre un sujet PFE et l'ensemble des
    candidats indexes, via des embeddings semantiques (sentence-transformers) +
    similarite cosinus, et retourne le classement decroissant. Contrairement au
    TF-IDF, chaque texte est encode independamment des autres : le score reste
    fiable meme avec peu de candidats dans la base, et capte les correspondances
    de sens (pas seulement les mots exacts partages)."""
    candidats = lister_candidats()
    if not candidats:
        return []

    modele = _get_modele()
    texte_sujet = _sujet_en_texte(sujet)
    textes_candidats = [_profil_candidat_en_texte(c) for c in candidats]

    embedding_sujet = modele.encode([texte_sujet])
    embeddings_candidats = modele.encode(textes_candidats)

    scores = cosine_similarity(embedding_sujet, embeddings_candidats).flatten()

    resultats = [
        {
            "candidat_id": candidat["id"],
            "candidat": candidat,
            "score": round(float(max(score, 0.0)) * 100, 2),
            "niveau_actuel": _niveau_actuel(candidat),
        }
        for candidat, score in zip(candidats, scores)
    ]
    resultats.sort(key=lambda r: r["score"], reverse=True)
    return resultats[:top_n]