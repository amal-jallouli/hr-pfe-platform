import time

from openai import OpenAI

from app.config import Config
from app.services.extraction.prompt import CV_EXTRACTION_PROMPT, parse_llm_json

# Gemini expose une couche de compatibilite OpenAI, ce qui permet de reutiliser
# le SDK openai standard plutot que d'ajouter une dependance google-generativeai.
GEMINI_BASE_URL = "https://generativelanguage.googleapis.com/v1beta/openai/"


def extraire_cv_gemini(texte_cv: str) -> dict:
    """Extrait les infos d'un CV via l'API Gemini (gratuite, quota genereux,
    sans carte bancaire). Premier maillon de la cascade d'extraction."""
    client = OpenAI(api_key=Config.GEMINI_API_KEY, base_url=GEMINI_BASE_URL)
    debut = time.time()

    reponse = client.chat.completions.create(
        model="gemini-3.6-flash",
        messages=[{"role": "user", "content": CV_EXTRACTION_PROMPT.format(texte_cv=texte_cv)}],
        max_tokens=8000,
    )

    temps_reponse = round(time.time() - debut, 3)
    contenu = reponse.choices[0].message.content
    resultat = parse_llm_json(contenu)
    resultat["_meta"] = {"source": "gemini", "temps_reponse_sec": temps_reponse}
    return resultat