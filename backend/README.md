# FinTech Application - Transferts d'Argent

Une application web professionnelle pour les transferts d'argent avec des parcours utilisateurs dynamiques, calcul automatique des frais (2.5%), et un tableau de bord d'administration.

## Architecture

L'application suit une architecture MVC (Modèle-Vue-Contrôleur) moderne avec séparation claire des responsabilités :

```
backend/
├── app/
│   ├── __init__.py          # Application Flask principale
│   ├── models/
│   │   └── models.py        # Modèles SQLAlchemy (User, Transaction, etc.)
│   ├── services/
│   │   └── business_services.py  # Logique métier
│   ├── routes/
│   │   └── api_routes.py    # Routes API REST
│   └── utils/               # Utilitaires (validators, helpers)
├── config/
│   └── config.py            # Configuration par environnement
├── tests/                   # Tests unitaires et d'intégration
├── migrations/              # Migrations de base de données
└── docs/                    # Documentation
```

## Fonctionnalités

### ✅ Implémenté
- **API REST complète** avec authentification JWT
- **Modèles de données** pour utilisateurs, transactions, pays, services mobiles
- **Services métier** pour la logique de calcul des frais et analytics
- **Configuration flexible** par environnement (dev/test/prod)
- **Base de données** avec SQLAlchemy et migrations
- **Frontend responsive** avec parcours utilisateurs dynamiques
- **Tableau de bord admin** avec statistiques et gestion
- **Système d'analytics** pour tracking des événements

### 🚧 En cours
- Intégration des paiements (Stripe)
- Authentification complète avec JWT
- Tests automatisés
- Dockerisation

## Installation

### Prérequis
- Python 3.8+
- pip

### Installation rapide

```bash
# Cloner le repository
cd backend/

# Créer un environnement virtuel
python -m venv venv
source venv/bin/activate  # Sur Windows: venv\Scripts\activate

# Installer les dépendances
pip install -r requirements.txt

# Configurer les variables d'environnement
cp .env.example .env
# Éditer .env avec vos valeurs

# Initialiser la base de données
flask db init
flask db migrate
flask db upgrade

# Lancer l'application
python run.py
```

L'application sera disponible sur http://localhost:5000

## API Endpoints

### Routes publiques
- `GET /api/v1/public/countries` - Liste des pays disponibles
- `GET /api/v1/public/countries/{code}/services` - Services mobiles d'un pays
- `POST /api/v1/public/calculate-fees` - Calcul des frais
- `POST /api/v1/public/log-event` - Logging d'événements

### Authentification
- `POST /api/v1/auth/register` - Inscription
- `POST /api/v1/auth/login` - Connexion

### API protégée (nécessite JWT)
- `POST /api/v1/transactions` - Créer une transaction
- `GET /api/v1/transactions` - Liste des transactions utilisateur
- `GET /api/v1/statistics` - Statistiques (admin seulement)
- `POST /api/v1/process-payment` - Traiter un paiement

## Configuration

L'application utilise des variables d'environnement pour la configuration :

- `FLASK_ENV` : Environnement (development/production)
- `SECRET_KEY` : Clé secrète Flask
- `DATABASE_URL` : URL de la base de données
- `JWT_SECRET_KEY` : Clé secrète JWT

Voir `.env.example` pour tous les paramètres disponibles.

## Base de données

### Modèles principaux

- **User** : Utilisateurs avec rôles (user/admin)
- **Transaction** : Transferts avec frais calculés
- **Country** : Pays supportés avec modes de réception
- **MobileService** : Services mobiles par pays
- **Visitor/Event** : Analytics et tracking

### Migrations

```bash
# Créer une nouvelle migration
flask db migrate -m "Description des changements"

# Appliquer les migrations
flask db upgrade

# Annuler la dernière migration
flask db downgrade
```

## Tests

```bash
# Lancer tous les tests
pytest

# Tests avec couverture
pytest --cov=app

# Tests spécifiques
pytest tests/test_api.py
```

## Déploiement

### Railway (recommandé)
L'application est optimisée pour Railway avec support automatique des variables d'environnement.

### Docker (bientôt disponible)
```bash
# Build et run
docker build -t fintech-app .
docker run -p 5000:5000 fintech-app
```

## Développement

### Structure du code
- **Modèles** : Définition des données et relations
- **Services** : Logique métier et calculs
- **Routes** : Endpoints API et gestion des requêtes
- **Utils** : Fonctions utilitaires et helpers

### Bonnes pratiques
- Utiliser les services pour toute logique métier
- Valider les données en entrée
- Logger les erreurs importantes
- Écrire des tests pour les nouvelles fonctionnalités

## Sécurité

- Authentification JWT pour les routes sensibles
- Hashage des mots de passe avec bcrypt
- Validation des données d'entrée
- Logs d'audit pour les transactions
- CORS configuré pour le frontend

## Support

Pour les questions ou problèmes :
1. Vérifier les logs dans `app.log`
2. Consulter la documentation dans `docs/`
3. Ouvrir une issue sur le repository

## Roadmap

- [ ] Intégration Stripe pour paiements
- [ ] Authentification complète avec refresh tokens
- [ ] Interface admin moderne
- [ ] Notifications email
- [ ] API mobile
- [ ] Support multi-devises
- [ ] Intégration bancaire