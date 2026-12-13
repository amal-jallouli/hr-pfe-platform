import json
import logging

from mistralai import Mistral
from groq import Groq

from app.config import Config

logger = logging.getLogger(__name__)

PROMPT_SUJET_PFE = """Tu es un assistant RH. A partir des notes en vrac ci-dessous, redige une
description structuree et professionnelle d'un sujet de PFE (Projet de Fin d'Etudes).

Notes du RH:
{notes}

Reponds UNIQUEMENT avec un JSON de la forme, sans texte avant/apres ni balises ```json:
{{
  "titre": "",
  "description": "",
  "niveau": "",
  "site": "",
  "duree": "",
  "nombre_stagiaires": 1,
  "competences_requises": []
}}

Pour "duree", indique une valeur du type "4 mois" ou "6 mois" si mentionnee ou
deductible du contexte (un PFE standard dure generalement 4 a 6 mois), sinon
laisse une chaine vide. Pour "nombre_stagiaires", indique un nombre entier
(1 par defaut si non precise) en interpretant aussi les formulations
courantes : "en binome" ou "par binome" = 2, "en trinome" = 3, "en groupe de X"
ou "equipe de X" = X, "individuel" ou "en solo" = 1.
"""


def _parser_json(contenu: str) -> dict:
    nettoye = contenu.strip().replace("```json", "").replace("```", "").strip()
    return json.loads(nettoye)


def _generer_avec_mistral(notes_rh: str) -> dict:
    client = Mistral(api_key=Config.MISTRAL_API_KEY)
    reponse = client.chat.complete(
        model="mistral-small-latest",
        messages=[{"role": "user", "content": PROMPT_SUJET_PFE.format(notes=notes_rh)}],
    )
    return _parser_json(reponse.choices[0].message.content)


def _generer_avec_groq(notes_rh: str) -> dict:
    client = Groq(api_key=Config.GROQ_API_KEY)
    reponse = client.chat.completions.create(
        model="openai/gpt-oss-120b",
        messages=[{"role": "user", "content": PROMPT_SUJET_PFE.format(notes=notes_rh)}],
    )
    return _parser_json(reponse.choices[0].message.content)


def generer_sujet_pfe(notes_rh: str) -> dict:
    """Genere un brouillon de sujet PFE via LLM, en cascade Mistral puis Groq
    (meme logique de resilience que le pipeline d'extraction de CV). Le resultat
    est renvoye pour relecture/edition par le RH, jamais enregistre directement."""
    for nom_service, fonction in (("mistral", _generer_avec_mistral), ("groq", _generer_avec_groq)):
        try:
            return fonction(notes_rh)
        except json.JSONDecodeError:
            logger.warning("%s a renvoye un JSON invalide pour la generation de sujet.", nom_service)
        except Exception as exc:  # noqa: BLE001 - on bascule sur le service suivant
            logger.warning("%s indisponible pour la generation de sujet (%s).", nom_service, exc)

    return {"erreur": "Le brouillon n'a pas pu etre genere (Mistral et Groq indisponibles). Reessayez ou redigez manuellement."}