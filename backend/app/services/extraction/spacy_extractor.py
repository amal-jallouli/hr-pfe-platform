import re

import spacy

# Modeles a telecharger : python -m spacy download fr_core_news_md
# et python -m spacy download en_core_web_sm
_NLP_CACHE = {}

TECH_DICT = [
    "Python", "Java", "JavaScript", "TypeScript", "React", "Angular", "Vue",
    "Flask", "Django", "FastAPI", "Node.js", "Spring", "Docker", "Kubernetes",
    "TensorFlow", "PyTorch", "scikit-learn", "SQL", "PostgreSQL", "MySQL",
    "MongoDB", "Elasticsearch", "Git", "Linux", "AWS", "Azure", "GCP",
    "C++", "C#", "PHP", "HTML", "CSS", "Kafka", "Redis", "Jenkins", "CI/CD",
]

DIPLOME_REGEX = re.compile(
    r"\b(Licence|Master|Bac(?:calaur[ée]at)?|Ing[ée]nieur|Doctorat|BTS|DUT)\b",
    re.IGNORECASE,
)
EMAIL_REGEX = re.compile(r"[\w.+-]+@[\w-]+\.[\w.-]+")
PHONE_REGEX = re.compile(r"(?:\+?\d{1,3}[\s.-]?)?\d{2}[\s.-]?\d{3}[\s.-]?\d{3}")


def _get_nlp(langue: str):
    modele = "fr_core_news_md" if langue == "fr" else "en_core_web_sm"
    if modele not in _NLP_CACHE:
        _NLP_CACHE[modele] = spacy.load(modele)
    return _NLP_CACHE[modele]


def _detecter_langue(texte: str) -> str:
    marqueurs_fr = ["experience", "formation", "competences", "langues", "projet"]
    marqueurs_en = ["experience", "education", "skills", "languages", "project"]
    score_fr = sum(m in texte.lower() for m in marqueurs_fr)
    score_en = sum(m in texte.lower() for m in marqueurs_en)
    return "fr" if score_fr >= score_en else "en"


def _nettoyer_texte(texte: str) -> str:
    texte = re.sub(r"[•●▪◦]", " ", texte)
    texte = re.sub(r"\s{2,}", " ", texte)
    texte = re.sub(r"\n{2,}", "\n", texte)
    return texte.strip()


def extraire_cv_spacy(texte_cv: str) -> dict:
    """Extraction offline (mode degrade) via spaCy NER + dictionnaire technique + regex.
    Utilise seulement si Mistral et Groq sont tous les deux indisponibles."""
    texte = _nettoyer_texte(texte_cv)
    langue = _detecter_langue(texte)
    nlp = _get_nlp(langue)
    doc = nlp(texte)

    organisations = list({ent.text for ent in doc.ents if ent.label_ in ("ORG", "MISC")})
    competences = [t for t in TECH_DICT if t.lower() in texte.lower()]
    diplomes = list(set(DIPLOME_REGEX.findall(texte)))
    email = EMAIL_REGEX.search(texte)
    telephone = PHONE_REGEX.search(texte)

    return {
        "informations_personnelles": {
            "nom": "",
            "email": email.group(0) if email else "",
            "telephone": telephone.group(0) if telephone else "",
            "ville": "",
        },
        "formation": [{"ecole": org, "diplome": "", "domaine": "", "date_debut": "", "date_fin": ""} for org in organisations],
        "experiences": [],
        "competences_techniques": competences,
        "domaines_competence": diplomes,
        "projets": [],
        "langues": [],
        "_meta": {"source": "spacy_regex", "langue_detectee": langue},
    }
