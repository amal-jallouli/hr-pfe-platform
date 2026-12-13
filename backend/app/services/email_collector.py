import os

from imap_tools import MailBox, AND

from app.config import Config

DOSSIER_CV = os.path.join(os.path.dirname(__file__), "..", "..", "stockage_cv")
EXTENSIONS_ACCEPTEES = (".pdf", ".docx")


def collecter_cv_depuis_boite_mail() -> list[str]:
    """Se connecte a la boite mail dediee, recupere les CV en piece jointe des
    emails non lus, les sauvegarde localement et retourne les chemins des fichiers."""
    os.makedirs(DOSSIER_CV, exist_ok=True)
    fichiers_recuperes = []

    with MailBox(Config.EMAIL_IMAP_HOST, Config.EMAIL_IMAP_PORT).login(
        Config.EMAIL_ADDRESS, Config.EMAIL_PASSWORD
    ) as mailbox:
        for message in mailbox.fetch(AND(seen=False)):
            for piece_jointe in message.attachments:
                if piece_jointe.filename.lower().endswith(EXTENSIONS_ACCEPTEES):
                    chemin = os.path.join(DOSSIER_CV, piece_jointe.filename)
                    with open(chemin, "wb") as f:
                        f.write(piece_jointe.payload)
                    fichiers_recuperes.append(chemin)

    return fichiers_recuperes
