from flask import Flask
from flask_sqlalchemy import SQLAlchemy
from flask_jwt_extended import JWTManager
from flask_cors import CORS
from flask_migrate import Migrate
import logging
from datetime import datetime

# Charger les variables d'environnement depuis .env
from dotenv import load_dotenv
load_dotenv()

from config.config import Config
from app.models.models import db
from app.routes.api_routes import api_bp, auth_bp, public_bp

# Configuration du logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('app.log'),
        logging.StreamHandler()
    ]
)

logger = logging.getLogger(__name__)

def create_app(config_class=Config):
    """Factory function pour créer l'application Flask"""
    app = Flask(__name__)

    # Configuration
    app.config.from_object(config_class)

    # Extensions
    db.init_app(app)
    migrate = Migrate(app, db)
    jwt = JWTManager(app)
    CORS(app)  # Pour permettre les requêtes cross-origin

    # Enregistrement des blueprints
    app.register_blueprint(public_bp)
    app.register_blueprint(auth_bp)
    app.register_blueprint(api_bp)

    # Routes de base
    @app.route('/')
    def index():
        return {
            'message': 'FinTech API - Transferts d\'argent',
            'version': '1.0.0',
            'status': 'running',
            'timestamp': datetime.now().isoformat()
        }

    @app.route('/health')
    def health():
        return {'status': 'healthy'}

    # Gestionnaire d'erreurs
    @app.errorhandler(404)
    def not_found(error):
        return {'success': False, 'message': 'Route non trouvée'}, 404

    @app.errorhandler(500)
    def internal_error(error):
        logger.error(f"Erreur 500: {str(error)}")
        return {'success': False, 'message': 'Erreur interne du serveur'}, 500

    # Initialisation de la base de données
    with app.app_context():
        try:
            db.create_all()
            logger.info("Base de données initialisée avec succès")
        except Exception as e:
            logger.error(f"Erreur initialisation base de données: {str(e)}")

    logger.info("Application FinTech créée avec succès")
    return app

if __name__ == '__main__':
    app = create_app()
    app.run(
        host='0.0.0.0',
        port=5000,
        debug=app.config['DEBUG']
    )