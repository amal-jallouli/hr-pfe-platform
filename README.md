# Plateforme RH — Gestion des candidatures PFE

Squelette complet (backend Flask + frontend React + Elasticsearch) pour le stage.
Chaque module (extraction, matching, dashboard...) est en place avec une implementation
de depart fonctionnelle, a affiner ensemble au fur et a mesure.

## Architecture

```
hr-pfe-platform/
├── backend/          Flask (API REST) + SQLite (utilisateurs, sujets PFE)
├── frontend/          React + Vite (interface web)
└── docker-compose.yml Elasticsearch (candidats indexes)
```

- **Elasticsearch** : stocke et indexe les fiches candidats extraites (recherche rapide).
- **SQLite/PostgreSQL** (via SQLAlchemy) : stocke les comptes utilisateurs et les sujets PFE.
- **Mistral / Groq / spaCy** : pipeline d'extraction de CV en cascade.

## Prerequis a installer

| Outil | Version conseillee | Verification |
|---|---|---|
| [Python](https://www.python.org/downloads/) | 3.11+ | `python --version` |
| [Node.js](https://nodejs.org/) | 20+ (inclut npm) | `node --version` |
| [Docker Desktop](https://www.docker.com/products/docker-desktop/) | recent | `docker --version` |
| [VS Code](https://code.visualstudio.com/) | recent | — |
| Extensions VS Code conseillees | Python, ESLint, Docker | — |

Cles API gratuites a creer avant de commencer :
- Mistral : https://console.mistral.ai → API Keys
- Groq : https://console.groq.com → API Keys

## Installation — Backend

```bash
cd backend
python -m venv venv

# Activer l'environnement virtuel
# Windows :
venv\Scripts\activate
# macOS/Linux :
source venv/bin/activate

pip install -r requirements.txt

# Modeles spaCy (fallback offline)
python -m spacy download fr_core_news_md
python -m spacy download en_core_web_sm

# Copier le fichier d'environnement et renseigner tes cles
cp .env.example .env   # (sous Windows : copy .env.example .env)
```

Ouvre `backend/.env` et remplis au minimum `MISTRAL_API_KEY` et `GROQ_API_KEY`.
Les identifiants email et Elasticsearch peuvent rester par defaut au debut (tu les
configureras quand tu attaqueras la collecte email).

Cree un premier compte administrateur :

```bash
python seed_admin.py
```

Cela cree `admin@example.com` / `admin123` — a changer une fois connecte.

## Installation — Elasticsearch (Docker)

Depuis la racine du projet (pas `backend/`) :

```bash
docker compose up -d
```

Verifie que ca tourne : http://localhost:9200 doit repondre un JSON avec le nom du cluster.

## Installation — Frontend

```bash
cd frontend
npm install
```

## Lancer le projet (3 terminaux dans VS Code)

Ouvre 3 terminaux VS Code (`Terminal > New Terminal`, puis le `+` pour en ouvrir d'autres).

**Terminal 1 — Elasticsearch** (deja lance via Docker, rien a faire, juste verifier `docker ps`)

**Terminal 2 — Backend**
```bash
cd backend
venv\Scripts\activate      # ou source venv/bin/activate sur macOS/Linux
python run.py
```
→ API disponible sur http://localhost:5000

**Terminal 3 — Frontend**
```bash
cd frontend
npm run dev
```
→ Interface disponible sur http://localhost:5173

Connecte-toi avec `admin@example.com` / `admin123`.

## Etat actuel du squelette

Ce qui est en place et fonctionnel des le depart :
- Authentification JWT + gestion des comptes (admin/RH)
- Upload manuel de CV + pipeline d'extraction cascade Mistral → Groq → spaCy
- Indexation et recherche multicritere dans Elasticsearch
- CRUD des sujets PFE + generation de brouillon par IA (formulaire + 1 appel LLM)
- Moteur de matching TF-IDF + similarite cosinus
- Dashboard avec KPIs (top competences, villes, langues, etablissements, evolution
  temporelle des candidatures, taux de succes du pipeline Mistral/Groq/spaCy)
- Export PDF (fiche individuelle) et Excel (liste globale)
- Collecte automatique par email (bouton "Collecter depuis la boite mail" sur la
  page Candidats -> IMAP -> pipeline d'extraction -> indexation)
- Deduplication des candidats par email (une nouvelle candidature met a jour la
  fiche existante au lieu d'en creer une doublon)
- Verification des roles : les routes de gestion des comptes (`/api/auth/users/*`)
  sont reservees au role `admin` via le decorateur `role_required`

Ce qu'il reste a construire ensemble :
- Etendre `role_required` aux autres routes sensibles si tu veux distinguer plus
  finement les droits admin/RH sur candidats, sujets, matching (pour l'instant
  seule la gestion des comptes est restreinte)
- Notification au candidat (accuse de reception automatique) — pas demande dans
  le cahier des charges initial, a voir si tu le veux
- Tests automatises

## Notes techniques utiles

- Le backend cree automatiquement les tables SQLite au premier lancement (`db.create_all()`).
- Le dossier `backend/stockage_cv/` (cree automatiquement) contient les CV uploades — il
  est dans `.gitignore`, ne pas versionner de vrais CV.
- `docker compose down` arrete Elasticsearch (`-v` en plus pour effacer les donnees indexees).
