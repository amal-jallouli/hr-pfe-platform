import time

from groq import Groq

from app.config import Config
from app.services.extraction.prompt import CV_EXTRACTION_PROMPT, parse_llm_json


def extraire_cv_groq(texte_cv: str) -> dict:
    """Extrait les infos d'un CV via l'API Groq (LLaMA 3.3 70B). Utilise si Mistral
    est indisponible."""
    client = Groq(api_key=Config.GROQ_API_KEY)
    debut = time.time()

    reponse = client.chat.completions.create(
        model="openai/gpt-oss-120b",
        messages=[{"role": "user", "content": CV_EXTRACTION_PROMPT.format(texte_cv=texte_cv)}],
        max_tokens=8000,
    )

    temps_reponse = round(time.time() - debut, 3)
    contenu = reponse.choices[0].message.content
    resultat = parse_llm_json(contenu)
    resultat["_meta"] = {"source": "groq", "temps_reponse_sec": temps_reponse}
    return resultat