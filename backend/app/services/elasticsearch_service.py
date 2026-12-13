from datetime import datetime

from elasticsearch import Elasticsearch

from app.config import Config

_es_client = None


def get_es_client() -> Elasticsearch:
    global _es_client
    if _es_client is None:
        _es_client = Elasticsearch(Config.ELASTICSEARCH_URL)
        if not _es_client.indices.exists(index=Config.ELASTICSEARCH_INDEX):
            _es_client.indices.create(index=Config.ELASTICSEARCH_INDEX)
    return _es_client


def trouver_candidat_par_email(email: str) -> dict | None:
    """Utilise pour la deduplication : un meme candidat peut postuler plusieurs fois."""
    if not email:
        return None
    es = get_es_client()
    resultat = es.search(
        index=Config.ELASTICSEARCH_INDEX,
        query={"match": {"informations_personnelles.email": email}},
        size=1,
    )
    hits = resultat["hits"]["hits"]
    if hits:
        return {"id": hits[0]["_id"], **hits[0]["_source"]}
    return None


def indexer_candidat(candidat_id: str, donnees: dict, deduplication: bool = True) -> tuple[str, bool]:
    """Indexe un candidat. Si deduplication=True et qu'un candidat avec le meme email
    existe deja, met a jour sa fiche (nouvelle candidature) au lieu d'en creer une
    doublon. Retourne (id_final, est_une_mise_a_jour)."""
    es = get_es_client()
    email = donnees.get("informations_personnelles", {}).get("email")

    donnees.setdefault("date_reception", datetime.utcnow().isoformat())

    if deduplication and email:
        existant = trouver_candidat_par_email(email)
        if existant:
            donnees["date_reception"] = existant.get("date_reception", donnees["date_reception"])
            donnees["derniere_candidature"] = datetime.utcnow().isoformat()
            es.index(index=Config.ELASTICSEARCH_INDEX, id=existant["id"], document=donnees)
            return existant["id"], True

    es.index(index=Config.ELASTICSEARCH_INDEX, id=candidat_id, document=donnees)
    return candidat_id, False


def obtenir_candidat(candidat_id: str) -> dict | None:
    es = get_es_client()
    try:
        resultat = es.get(index=Config.ELASTICSEARCH_INDEX, id=candidat_id)
        return resultat["_source"]
    except Exception:
        return None
def supprimer_candidat(candidat_id): 
    es = get_es_client()
    try:
        es.delete(index=Config.ELASTICSEARCH_INDEX, id=candidat_id)
        return True
    except Exception: 
        return False


def lister_candidats(taille: int = 100) -> list[dict]:
    es = get_es_client()
    resultat = es.search(index=Config.ELASTICSEARCH_INDEX, query={"match_all": {}}, size=taille)
    return [{"id": hit["_id"], **hit["_source"]} for hit in resultat["hits"]["hits"]]


def rechercher_candidats(competence: str = None, ville: str = None, langue: str = None) -> list[dict]:
    """Recherche multicritere (competence, ville, langue)."""
    es = get_es_client()
    filtres = []
    if competence:
        filtres.append({"match": {"competences_techniques": competence}})
    if ville:
        filtres.append({"match": {"informations_personnelles.ville": ville}})
    if langue:
        filtres.append({"match": {"langues": langue}})

    requete = {"bool": {"must": filtres}} if filtres else {"match_all": {}}
    resultat = es.search(index=Config.ELASTICSEARCH_INDEX, query=requete, size=200)
    return [{"id": hit["_id"], **hit["_source"]} for hit in resultat["hits"]["hits"]]
