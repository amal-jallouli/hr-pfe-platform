from datetime import datetime

from app.extensions import db


class SujetPFE(db.Model):
    __tablename__ = "sujets_pfe"

    id = db.Column(db.Integer, primary_key=True)
    titre = db.Column(db.String(200), nullable=False)
    description = db.Column(db.Text, nullable=False)
    niveau = db.Column(db.String(50))  # ex: Ingenieur, Licence, Master
    site = db.Column(db.String(120))
    duree = db.Column(db.String(50))
    nombre_stagiaires = db.Column(db.Integer, default=1)
    competences_requises = db.Column(db.Text)  # liste separee par des virgules
    date_creation = db.Column(db.DateTime, default=datetime.utcnow)

    def to_dict(self):
        return {
            "id": self.id,
            "titre": self.titre,
            "description": self.description,
            "niveau": self.niveau,
            "site": self.site,
             "duree": self.duree, 
             "nombre_stagiaires": self.nombre_stagiaires,
            "competences_requises": (self.competences_requises or "").split(",") if self.competences_requises else [],
            "date_creation": self.date_creation.isoformat() if self.date_creation else None,
        }
