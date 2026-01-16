from flask import Blueprint, request, jsonify, current_app
from flask_jwt_extended import jwt_required, get_jwt_identity
from app.services.business_services import (
    UserService, TransactionService, AnalyticsService, CountryService
)
from app.models.models import db
import logging

# Créer les blueprints
api_bp = Blueprint('api', __name__, url_prefix='/api/v1')
auth_bp = Blueprint('auth', __name__, url_prefix='/api/v1/auth')
public_bp = Blueprint('public', __name__, url_prefix='/api/v1/public')

logger = logging.getLogger(__name__)

# Routes publiques
@public_bp.route('/countries', methods=['GET'])
def get_countries():
    """Récupérer la liste des pays disponibles"""
    try:
        countries = CountryService.get_available_countries()
        return jsonify({
            'success': True,
            'data': [country.to_dict() for country in countries]
        })
    except Exception as e:
        logger.error(f"Erreur récupération pays: {str(e)}")
        return jsonify({'success': False, 'message': 'Erreur serveur'}), 500

@public_bp.route('/countries/<code>/services', methods=['GET'])
def get_mobile_services(code):
    """Récupérer les services mobiles d'un pays"""
    try:
        services = CountryService.get_mobile_services(code.upper())
        return jsonify({
            'success': True,
            'data': [service.to_dict() for service in services]
        })
    except Exception as e:
        logger.error(f"Erreur récupération services: {str(e)}")
        return jsonify({'success': False, 'message': 'Erreur serveur'}), 500

@public_bp.route('/calculate-fees', methods=['POST'])
def calculate_fees():
    """Calculer les frais pour un montant"""
    try:
        data = request.get_json()
        amount = float(data.get('amount', 0))

        if amount <= 0:
            return jsonify({'success': False, 'message': 'Montant invalide'}), 400

        result = TransactionService.calculate_fees(amount)
        return jsonify({'success': True, 'data': result})

    except ValueError:
        return jsonify({'success': False, 'message': 'Montant invalide'}), 400
    except Exception as e:
        logger.error(f"Erreur calcul frais: {str(e)}")
        return jsonify({'success': False, 'message': 'Erreur serveur'}), 500

@public_bp.route('/log-event', methods=['POST'])
def log_event():
    """Enregistrer un événement (analytics)"""
    try:
        data = request.get_json()
        ip = request.remote_addr

        AnalyticsService.log_event(
            ip_address=ip,
            event_type=data.get('type'),
            event_data=data.get('data')
        )

        return jsonify({'success': True})

    except Exception as e:
        logger.error(f"Erreur logging événement: {str(e)}")
        return jsonify({'success': False, 'message': 'Erreur serveur'}), 500

# Routes d'authentification
@auth_bp.route('/register', methods=['POST'])
def register():
    """Inscription d'un nouvel utilisateur"""
    try:
        data = request.get_json()

        required_fields = ['email', 'password', 'first_name', 'last_name']
        if not all(field in data for field in required_fields):
            return jsonify({'success': False, 'message': 'Champs requis manquants'}), 400

        user = UserService.create_user(
            email=data['email'],
            password=data['password'],
            first_name=data['first_name'],
            last_name=data['last_name']
        )

        # Log l'événement
        AnalyticsService.log_event(
            ip_address=request.remote_addr,
            event_type='user_registered',
            event_data={'user_id': user.id}
        )

        return jsonify({
            'success': True,
            'message': 'Utilisateur créé avec succès',
            'data': user.to_dict()
        }), 201

    except ValueError as e:
        return jsonify({'success': False, 'message': str(e)}), 400
    except Exception as e:
        logger.error(f"Erreur inscription: {str(e)}")
        return jsonify({'success': False, 'message': 'Erreur serveur'}), 500

@auth_bp.route('/login', methods=['POST'])
def login():
    """Connexion utilisateur"""
    try:
        data = request.get_json()

        if not data.get('email') or not data.get('password'):
            return jsonify({'success': False, 'message': 'Email et mot de passe requis'}), 400

        user = UserService.authenticate_user(data['email'], data['password'])

        if not user:
            return jsonify({'success': False, 'message': 'Identifiants invalides'}), 401

        # Ici on pourrait générer un JWT token
        # Pour l'instant, on retourne juste les infos utilisateur

        # Log l'événement
        AnalyticsService.log_event(
            ip_address=request.remote_addr,
            event_type='user_login',
            event_data={'user_id': user.id}
        )

        return jsonify({
            'success': True,
            'message': 'Connexion réussie',
            'data': user.to_dict()
        })

    except Exception as e:
        logger.error(f"Erreur connexion: {str(e)}")
        return jsonify({'success': False, 'message': 'Erreur serveur'}), 500

# Routes API protégées
@api_bp.route('/transactions', methods=['POST'])
@jwt_required()  # À implémenter avec JWT
def create_transaction():
    """Créer une nouvelle transaction"""
    try:
        user_id = get_jwt_identity()  # À implémenter
        data = request.get_json()

        required_fields = ['amount', 'country', 'reception_mode']
        if not all(field in data for field in required_fields):
            return jsonify({'success': False, 'message': 'Champs requis manquants'}), 400

        # Validation du pays
        country = CountryService.get_country_by_code(data['country'])
        if not country:
            return jsonify({'success': False, 'message': 'Pays non supporté'}), 400

        # Validation du mode de réception
        if data['reception_mode'] not in country.to_dict()['available_modes']:
            return jsonify({'success': False, 'message': 'Mode de réception non disponible pour ce pays'}), 400

        transaction = TransactionService.create_transaction(
            user_id=user_id,
            amount=float(data['amount']),
            country=data['country'],
            reception_mode=data['reception_mode'],
            phone_number=data.get('phone_number'),
            service_name=data.get('service_name'),
            iban=data.get('iban'),
            account_holder=data.get('account_holder')
        )

        # Log l'événement
        AnalyticsService.log_event(
            ip_address=request.remote_addr,
            event_type='transaction_created',
            event_data={'transaction_id': transaction.id, 'amount': transaction.total_amount}
        )

        return jsonify({
            'success': True,
            'message': 'Transaction créée avec succès',
            'data': transaction.to_dict()
        }), 201

    except ValueError as e:
        return jsonify({'success': False, 'message': str(e)}), 400
    except Exception as e:
        logger.error(f"Erreur création transaction: {str(e)}")
        return jsonify({'success': False, 'message': 'Erreur serveur'}), 500

@api_bp.route('/transactions', methods=['GET'])
@jwt_required()
def get_transactions():
    """Récupérer les transactions de l'utilisateur"""
    try:
        user_id = get_jwt_identity()
        page = int(request.args.get('page', 1))
        per_page = int(request.args.get('per_page', 20))

        pagination = TransactionService.get_user_transactions(user_id, page, per_page)

        return jsonify({
            'success': True,
            'data': {
                'transactions': [t.to_dict() for t in pagination.items],
                'pagination': {
                    'page': pagination.page,
                    'per_page': pagination.per_page,
                    'total': pagination.total,
                    'pages': pagination.pages,
                    'has_next': pagination.has_next,
                    'has_prev': pagination.has_prev
                }
            }
        })

    except Exception as e:
        logger.error(f"Erreur récupération transactions: {str(e)}")
        return jsonify({'success': False, 'message': 'Erreur serveur'}), 500

@api_bp.route('/statistics', methods=['GET'])
@jwt_required()
def get_statistics():
    """Récupérer les statistiques (admin seulement)"""
    try:
        user_id = get_jwt_identity()
        user = UserService.get_user_by_id(user_id)

        if user.role != 'admin':
            return jsonify({'success': False, 'message': 'Accès non autorisé'}), 403

        stats = AnalyticsService.get_statistics()
        return jsonify({'success': True, 'data': stats})

    except Exception as e:
        logger.error(f"Erreur récupération statistiques: {str(e)}")
        return jsonify({'success': False, 'message': 'Erreur serveur'}), 500

@api_bp.route('/process-payment', methods=['POST'])
@jwt_required()
def process_payment():
    """Simuler le traitement d'un paiement"""
    try:
        data = request.get_json()
        amount = data.get('amount', 0)

        # Ici on intégrerait Stripe, PayPal, etc.
        # Pour l'instant, on simule

        AnalyticsService.log_event(
            ip_address=request.remote_addr,
            event_type='payment_processed',
            event_data={'amount': amount}
        )

        return jsonify({
            'success': True,
            'message': 'Paiement traité avec succès',
            'transaction_id': f'txn_{datetime.now().timestamp()}'
        })

    except Exception as e:
        logger.error(f"Erreur traitement paiement: {str(e)}")
        return jsonify({'success': False, 'message': 'Erreur serveur'}), 500