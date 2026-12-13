"""Cree un premier compte administrateur.
Usage: python seed_admin.py
"""
from app import create_app
from app.extensions import db
from app.models.user import User

app = create_app()

with app.app_context():
    if User.query.filter_by(email="admin@example.com").first():
        print("Le compte admin@example.com existe deja.")
    else:
        admin = User(nom="Administrateur", email="admin@example.com", role="admin")
        admin.set_password("admin123")
        db.session.add(admin)
        db.session.commit()
        print("Compte admin cree : admin@example.com / admin123 (a changer !)")
