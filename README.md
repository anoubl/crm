# CRM — Gestion de la relation client

Application Django (MVT) pour centraliser clients, prospects, interactions et comptes utilisateurs.

## Prérequis

- Python 3.12+
- PostgreSQL accessible avec les identifiants du fichier `.env`

## Installation

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
copy .env.example .env
```

Renseignez `.env` si besoin. Valeurs locales attendues :

```
POSTGRES_HOST=localhost
POSTGRES_PORT=5432
POSTGRES_USER=admin
POSTGRES_PASSWORD=admin
POSTGRES_DB=crm_db
```

Créez la base si elle n'existe pas, puis :

```powershell
python manage.py migrate
python manage.py seed_crm
python manage.py runserver
```

Ouvrez http://127.0.0.1:8000/connexion/

## Déploiement Railway

Le service web doit recevoir les variables `POSTGRES_*` du service Postgres. `POSTGRES_HOST` doit être le domaine privé, par exemple `postgres.railway.internal`.

Au démarrage, Railway applique les migrations, collecte les fichiers statiques, crée les comptes de test, puis lance Gunicorn.

## Comptes de test

| Login | Mot de passe | Rôle |
| --- | --- | --- |
| `admin` | `Admin123!` | Administrateur |
| `commercial` | `Commercial123!` | Commercial |
| `responsable` | `Responsable123!` | Responsable commercial |

## Rôles

- **Commercial** : contacts, prospects, interactions, archivage.
- **Responsable commercial** : consultation, recherche, statut prospect, historique, archives.
- **Administrateur** : comptes, rôles et désactivation. Pas d'accès aux contacts.

L'administration métier se fait dans l'application (`/administration/comptes/`), pas uniquement via `/admin/`.
