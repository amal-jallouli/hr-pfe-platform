import json

CV_EXTRACTION_PROMPT = """Analyse ce CV et extrais les informations en JSON.
Reponds UNIQUEMENT avec le JSON, sans texte avant ou apres, sans balises ```json.

Structure attendue:
{{
  "informations_personnelles": {{"nom": "", "email": "", "telephone": "", "ville": ""}},
  "formation": [{{"ecole": "", "diplome": "", "domaine": "", "date_debut": "", "date_fin": ""}}],
  "experiences": [{{"entreprise": "", "poste": "", "date_debut": "", "date_fin": "", "description": ""}}],
  "competences_techniques": [],
  "domaines_competence": [],
  "projets": [{{"titre": "", "technologies": "", "description": ""}}],
  "langues": []
}}

Contraintes:
- JSON valide uniquement, sans preambule ni commentaire.
- Utilise [] pour les listes vides, "" pour les chaines absentes.
- Le champ "ville" doit etre rempli des que le CV mentionne une localisation
  (adresse, en-tete avec coordonnees, section contact...), meme si elle est
  combinee avec un code postal, un pays ou d'autres informations. Exemple :
  "Sfax, Tunisie 3000" -> ville = "Sfax". Ne laisse ce champ vide que si
  aucune ville n'apparait nulle part dans le texte.
- Le CV peut contenir PLUSIEURS sections d'experience distinctes (ex:
  "Professional Experience", "Academic Experience", "Projets", "Stages"...).
  Tu DOIS extraire CHAQUE entree individuelle de TOUTES ces sections, sans
  jamais en fusionner ou en omettre aucune, meme s'il y en a beaucoup.
- Regle de repartition experiences / projets : mets une entree dans
  "experiences" si un employeur, une entreprise ou une organisation est
  mentionne (stage, alternance, poste, benevolat associatif...). Mets-la
  dans "projets" si c'est un projet academique, personnel ou de fin d'annee
  SANS employeur externe. Dans les deux cas, le champ titre/poste ne doit
  JAMAIS rester vide : utilise l'intitule du projet ou du poste tel qu'ecrit
  dans le CV (ex: "Final year project", "ChatBot", "Ai Driver monitor").
- Le fait de lister une technologie dans "competences_techniques" ne
  dispense JAMAIS de creer aussi l'entree correspondante dans "experiences"
  ou "projets" avec son titre, ses dates et sa description : les deux
  listes sont independantes et doivent toutes les deux etre completes.
- Pour chaque experience/projet, le champ "description" doit resumer en une
  phrase le travail effectue ET lister les technologies/outils mentionnes
  dans le texte source (ex: CNN, TensorFlow, OpenCV, Docker...), meme si le
  CV les presente sous forme de liste courte apres le titre plutot que dans
  un paragraphe. Ne laisse jamais ce champ vide si des details techniques
  sont mentionnes dans le texte source pour cette entree.

Texte du CV:
{texte_cv}
"""


def parse_llm_json(raw_response: str) -> dict:
    """Nettoie et parse la reponse JSON renvoyee par un LLM."""
    cleaned = raw_response.strip()
    for fence in ("```json", "```"):
        cleaned = cleaned.replace(fence, "")
    cleaned = cleaned.strip()
    try:
        return json.loads(cleaned)
    except json.JSONDecodeError:
        return {"succes": False, "erreur": "JSON invalide", "raw": raw_response}