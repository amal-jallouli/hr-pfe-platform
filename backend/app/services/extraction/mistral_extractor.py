import time

from mistralai import Mistral

from app.config import Config
from app.services.extraction.prompt import CV_EXTRACTION_PROMPT, parse_llm_json


def extraire_cv_mistral(texte_cv: str) -> dict:
    """Extrait les infos d'un CV via l'API Mistral. Leve une exception si indisponible
    (la cascade du pipeline se charge de basculer sur Groq)."""
    client = Mistral(api_key=Config.MISTRAL_API_KEY)
    debut = time.time()

    reponse = client.chat.complete(
        model="mistral-small-latest",
        messages=[{"role": "user", "content": CV_EXTRACTION_PROMPT.format(texte_cv=texte_cv)}],
        max_tokens=8000,
    )

    temps_reponse = round(time.time() - debut, 3)
    contenu = reponse.choices[0].message.content
    resultat = parse_llm_json(contenu)
    resultat["_meta"] = {"source": "mistral", "temps_reponse_sec": temps_reponse}
    return resultat