import os

import fitz  # PyMuPDF
from docx import Document


def lire_cv(chemin_fichier: str) -> str:
    """Lit un CV et retourne son texte brut, en detectant le format via l'extension."""
    extension = os.path.splitext(chemin_fichier)[1].lower()

    if extension == ".pdf":
        return _lire_pdf(chemin_fichier)
    elif extension == ".docx":
        return _lire_docx(chemin_fichier)
    else:
        raise ValueError(f"Format non supporte: {extension} (seuls .pdf et .docx sont acceptes)")


def _lire_pdf(chemin_fichier: str) -> str:
    texte = []
    with fitz.open(chemin_fichier) as doc:
        for page in doc:
            texte.append(page.get_text())
    return "\n".join(texte)


def _lire_docx(chemin_fichier: str) -> str:
    document = Document(chemin_fichier)
    return "\n".join(p.text for p in document.paragraphs)
