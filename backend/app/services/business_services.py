from app.models.models import db, User, Transaction, Visitor, Event, Country, MobileService
from datetime import datetime, timedelta
import json

class UserService:
    """Service de gestion des utilisateurs"""

    @staticmethod
    def create_user(email, password, first_name, last_name, role='user'):
        """Créer un nouvel utilisateur"""
        if User.query.filter_by(email=email).first():
            raise ValueError("Email déjà utilisé")

        user = User(
            email=email,
            first_name=first_name,
            last_name=last_name,
            role=role
        )
        user.set_password(password)

        db.session.add(user)
        db.session.commit()
        return user

    @staticmethod
    def authenticate_user(email, password):
        """Authentifier un utilisateur"""
        user = User.query.filter_by(email=email).first()
        if user and user.check_password(password) and user.is_active:
            return user
        return None

    @staticmethod
    def get_user_by_id(user_id):
        """Récupérer un utilisateur par ID"""
        return User.query.get(user_id)

class TransactionService:
    """Service de gestion des transactions"""

    FEE_RATE = 0.025  # 2.5%

    @staticmethod
    def calculate_fees(amount):
        """Calculer les frais"""
        fees = amount * TransactionService.FEE_RATE
        total = amount + fees
        return {
            'amount': amount,
            'fees': round(fees, 2),
            'total': round(total, 2),
            'net_amount': amount
        }

    @staticmethod
    def create_transaction(user_id, amount, country, reception_mode, **kwargs):
        """Créer une nouvelle transaction"""
        calc = TransactionService.calculate_fees(amount)

        transaction = Transaction(
            user_id=user_id,
            amount_requested=calc['amount'],
            fees=calc['fees'],
            total_amount=calc['total'],
            net_amount=calc['net_amount'],
            country=country,
            reception_mode=reception_mode,
            **kwargs
        )

        db.session.add(transaction)
        db.session.commit()
        return transaction

    @staticmethod
    def update_transaction_status(transaction_id, status):
        """Mettre à jour le statut d'une transaction"""
        transaction = Transaction.query.get(transaction_id)
        if transaction:
            transaction.status = status
            if status == 'completed':
                transaction.completed_at = datetime.utcnow()
            db.session.commit()
        return transaction

    @staticmethod
    def get_user_transactions(user_id, page=1, per_page=20):
        """Récupérer les transactions d'un utilisateur"""
        return Transaction.query.filter_by(user_id=user_id)\
            .order_by(Transaction.created_at.desc())\
            .paginate(page=page, per_page=per_page, error_out=False)

class AnalyticsService:
    """Service d'analyses et statistiques"""

    @staticmethod
    def log_visitor(ip_address, user_agent, page):
        """Enregistrer une visite"""
        visitor = Visitor(
            ip_address=ip_address,
            user_agent=user_agent,
            page=page
        )
        db.session.add(visitor)
        db.session.commit()
        return visitor

    @staticmethod
    def log_event(ip_address, event_type, event_data, user_id=None):
        """Enregistrer un événement"""
        event = Event(
            user_id=user_id,
            ip_address=ip_address,
            event_type=event_type,
            event_data=json.dumps(event_data) if event_data else None
        )
        db.session.add(event)
        db.session.commit()
        return event

    @staticmethod
    def get_statistics():
        """Récupérer les statistiques générales"""
        # Visiteurs uniques
        unique_visitors = db.session.query(Visitor.ip_address).distinct().count()

        # Visites totales
        total_visits = Visitor.query.count()

        # Transactions
        total_transactions = Transaction.query.count()
        total_amount = db.session.query(db.func.sum(Transaction.total_amount)).scalar() or 0

        # Erreurs
        total_errors = Event.query.filter_by(event_type='error').count()

        # Top pays
        top_countries = db.session.query(
            Transaction.country,
            db.func.count(Transaction.id).label('count')
        ).group_by(Transaction.country)\
         .order_by(db.desc('count')).limit(5).all()

        # Top modes
        top_modes = db.session.query(
            Transaction.reception_mode,
            db.func.count(Transaction.id).label('count')
        ).group_by(Transaction.reception_mode)\
         .order_by(db.desc('count')).limit(5).all()

        return {
            'uniqueVisitors': unique_visitors,
            'totalVisits': total_visits,
            'totalTransactions': total_transactions,
            'totalAmount': float(total_amount),
            'totalErrors': total_errors,
            'topCountries': [{'country': c[0], 'count': c[1]} for c in top_countries],
            'topModes': [{'mode': m[0], 'count': m[1]} for m in top_modes]
        }

class CountryService:
    """Service de gestion des pays et services mobiles"""

    @staticmethod
    def get_available_countries():
        """Récupérer tous les pays disponibles"""
        return Country.query.filter_by(is_active=True).all()

    @staticmethod
    def get_country_by_code(code):
        """Récupérer un pays par code"""
        return Country.query.filter_by(code=code, is_active=True).first()

    @staticmethod
    def get_mobile_services(country_code):
        """Récupérer les services mobiles d'un pays"""
        return MobileService.query.filter_by(
            country_code=country_code,
            is_active=True
        ).all()

    @staticmethod
    def initialize_default_data():
        """Initialiser les données par défaut"""
        # Pays par défaut
        default_countries = [
            {'code': 'FRA', 'name': 'France', 'flag': '🇫🇷', 'modes': ['bank']},
            {'code': 'SEN', 'name': 'Sénégal', 'flag': '🇸🇳', 'modes': ['phone']},
            {'code': 'CMR', 'name': 'Cameroun', 'flag': '🇨🇲', 'modes': ['phone']},
            {'code': 'USA', 'name': 'États-Unis', 'flag': '🇺🇸', 'modes': ['bank']},
            {'code': 'GBR', 'name': 'Royaume-Uni', 'flag': '🇬🇧', 'modes': ['bank']}
        ]

        for country_data in default_countries:
            if not Country.query.filter_by(code=country_data['code']).first():
                country = Country(
                    code=country_data['code'],
                    name=country_data['name'],
                    flag_emoji=country_data['flag'],
                    available_modes=json.dumps(country_data['modes'])
                )
                db.session.add(country)

        # Services mobiles par défaut
        default_services = [
            {'country': 'SEN', 'services': ['Wave', 'Orange Money']},
            {'country': 'CMR', 'services': ['MTN Mobile Money', 'Orange Money']}
        ]

        for service_data in default_services:
            for service_name in service_data['services']:
                if not MobileService.query.filter_by(
                    country_code=service_data['country'],
                    name=service_name
                ).first():
                    service = MobileService(
                        country_code=service_data['country'],
                        name=service_name
                    )
                    db.session.add(service)

        db.session.commit()