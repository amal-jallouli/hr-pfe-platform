import io
import textwrap

import pandas as pd
from reportlab.lib.pagesizes import A4
from reportlab.pdfgen import canvas

LARGEUR_PAGE, HAUTEUR_PAGE = A4
MARGE_GAUCHE = 50
MARGE_HAUT = 50
MARGE_BAS = 50


def exporter_candidats_excel(candidats: list[dict]) -> io.BytesIO:
    """Exporte une liste de candidats (ou un seul) au format Excel."""
    lignes = []
    for c in candidats:
        infos = c.get("informations_personnelles", {})
        lignes.append({
            "Nom": infos.get("nom", ""),
            "Email": infos.get("email", ""),
            "Telephone": infos.get("telephone", ""),
            "Ville": infos.get("ville", ""),
            "Competences": ", ".join(c.get("competences_techniques", [])),
            "Langues": ", ".join(c.get("langues", [])),
        })
    df = pd.DataFrame(lignes)

    buffer = io.BytesIO()
    df.to_excel(buffer, index=False, engine="openpyxl")
    buffer.seek(0)
    return buffer


class _RedacteurPdf:
    """Petit gestionnaire de position/pagination pour reportlab, evite de
    ecrire du texte hors page et gere les sauts de page automatiquement."""

    def __init__(self, canevas: canvas.Canvas):
        self.c = canevas
        self.y = HAUTEUR_PAGE - MARGE_HAUT

    def _nouvelle_page_si_besoin(self, hauteur_necessaire: float):
        if self.y - hauteur_necessaire < MARGE_BAS:
            self.c.showPage()
            self.y = HAUTEUR_PAGE - MARGE_HAUT

    def titre(self, texte: str, taille: int = 16):
        self._nouvelle_page_si_besoin(taille + 10)
        self.c.setFont("Helvetica-Bold", taille)
        self.c.drawString(MARGE_GAUCHE, self.y, texte)
        self.y -= taille + 10

    def sous_titre(self, texte: str):
        self._nouvelle_page_si_besoin(20)
        self.c.setFont("Helvetica-Bold", 13)
        self.c.drawString(MARGE_GAUCHE, self.y, texte)
        self.y -= 18

    def ligne(self, texte: str, gras: bool = False, indentation: int = 0):
        police = "Helvetica-Bold" if gras else "Helvetica"
        self.c.setFont(police, 11)
        largeur_max = 95 - indentation // 5
        for sous_ligne in textwrap.wrap(texte, width=max(largeur_max, 20)) or [""]:
            self._nouvelle_page_si_besoin(14)
            self.c.drawString(MARGE_GAUCHE + indentation, self.y, sous_ligne)
            self.y -= 14

    def espace(self, hauteur: int = 10):
        self.y -= hauteur


def exporter_candidat_pdf(candidat: dict) -> io.BytesIO:
    """Exporte la fiche complete d'un candidat au format PDF (coordonnees,
    competences, formation, experiences, projets, langues), avec pagination
    automatique si le contenu depasse une page."""
    buffer = io.BytesIO()
    c = canvas.Canvas(buffer, pagesize=A4)
    r = _RedacteurPdf(c)
    infos = candidat.get("informations_personnelles", {})

    r.titre(infos.get("nom") or "Candidat")

    r.sous_titre("Coordonnees")
    r.ligne(f"Email : {infos.get('email', '-')}")
    r.ligne(f"Telephone : {infos.get('telephone', '-')}")
    r.ligne(f"Ville : {infos.get('ville', '-')}")
    r.espace()

    r.sous_titre("Competences")
    r.ligne(", ".join(candidat.get("competences_techniques", [])) or "-")
    r.espace()

    formation = candidat.get("formation", [])
    if formation:
        r.sous_titre("Formation")
        for f in formation:
            r.ligne(f"{f.get('diplome', '')} - {f.get('ecole', '')} ({f.get('date_debut', '')} - {f.get('date_fin', '')})", gras=True)
        r.espace()

    experiences = candidat.get("experiences", [])
    if experiences:
        r.sous_titre("Experiences")
        for exp in experiences:
            r.ligne(f"{exp.get('poste', '')} - {exp.get('entreprise', '')} ({exp.get('date_debut', '')} - {exp.get('date_fin', '')})", gras=True)
            if exp.get("description"):
                r.ligne(exp["description"], indentation=15)
            r.espace(6)
        r.espace(4)

    projets = candidat.get("projets", [])
    if projets:
        r.sous_titre("Projets")
        for p in projets:
            titre_projet = p.get("titre", "")
            if p.get("technologies"):
                titre_projet += f" — {p['technologies']}"
            r.ligne(titre_projet, gras=True)
            if p.get("description"):
                r.ligne(p["description"], indentation=15)
            r.espace(6)
        r.espace(4)

    r.sous_titre("Langues")
    r.ligne(", ".join(candidat.get("langues", [])) or "-")

    c.save()
    buffer.seek(0)
    return buffer