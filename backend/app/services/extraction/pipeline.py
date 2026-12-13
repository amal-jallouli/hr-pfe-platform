import logging

from app.services.extraction.lecteur_cv import lire_cv
from app.services.extraction.gemini_extractor import extraire_cv_gemini
from app.services.extraction.mistral_extractor import extraire_cv_mistral
from app.services.extraction.groq_extractor import extraire_cv_groq
from app.services.extraction.spacy_extractor import extraire_cv_spacy
from app.services.cleaning_utils import purger_champs_vides

logger = logging.getLogger(__name__)


def extraire_cv(chemin_fichier: str) -> dict:
    """Pipeline hybride en cascade:
    1. Lit le CV (PDF/DOCX).
    2. Essaie Gemini (quota gratuit le plus genereux).
    3. Si echec, essaie Mistral.
    4. Si echec, essaie Groq.
    5. Si aucun service en ligne n'est disponible, bascule en mode offline (spaCy + Regex).
    6. Nettoie et retourne le resultat structure.
    """
    texte_cv = lire_cv(chemin_fichier)

    for nom_service, fonction in (
        ("gemini", extraire_cv_gemini),
        ("mistral", extraire_cv_mistral),
        ("groq", extraire_cv_groq),
    ):
        try:
            resultat = fonction(texte_cv)
            if resultat.get("succes", True) is not False:
                return purger_champs_vides(resultat)
            logger.warning("%s a renvoye un JSON invalide, tentative suivante. Reponse brute (premiers 1500 caracteres): %s",nom_service,str(resultat.get("raw", ""))[:1500],)
        except Exception as exc:  # noqa: BLE001 - on veut basculer sur le service suivant
            logger.warning("%s indisponible (%s), tentative suivante.", nom_service, exc)

    logger.info("Aucun LLM disponible, bascule en mode offline (spaCy + Regex).")
    resultat_offline = extraire_cv_spacy(texte_cv)
    return purger_champs_vides(resultat_offline)