import re
from typing import Optional, Dict, Any
import logging

logger = logging.getLogger(__name__)

class ValidationError(Exception):
    """Exception pour les erreurs de validation"""
    pass

def validate_email(email: str) -> bool:
    """Valider le format d'un email"""
    pattern = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
    return re.match(pattern, email) is not None

def validate_password(password: str) -> bool:
    """Valider la complexité du mot de passe"""
    # Au moins 8 caractères, une majuscule, une minuscule, un chiffre
    if len(password) < 8:
        return False
    if not re.search(r'[A-Z]', password):
        return False
    if not re.search(r'[a-z]', password):
        return False
    if not re.search(r'\d', password):
        return False
    return True

def validate_amount(amount: float) -> bool:
    """Valider un montant"""
    return isinstance(amount, (int, float)) and amount > 0 and amount <= 100000

def validate_country_code(code: str) -> bool:
    """Valider un code pays (ISO 3166-1 alpha-2)"""
    return isinstance(code, str) and len(code) == 2 and code.isalpha()

def sanitize_string(text: str, max_length: int = 255) -> str:
    """Nettoyer et limiter la longueur d'une chaîne"""
    if not isinstance(text, str):
        return ""
    # Supprimer les caractères de contrôle et limiter la longueur
    cleaned = re.sub(r'[\x00-\x1f\x7f-\x9f]', '', text)
    return cleaned[:max_length].strip()

def format_currency(amount: float, currency: str = 'EUR') -> str:
    """Formatter un montant en devise"""
    try:
        return f"{amount:,.2f} {currency}"
    except (ValueError, TypeError):
        return f"0.00 {currency}"

def calculate_percentage(part: float, total: float) -> float:
    """Calculer un pourcentage"""
    if total == 0:
        return 0.0
    return round((part / total) * 100, 2)

def safe_divide(numerator: float, denominator: float, default: float = 0.0) -> float:
    """Division sécurisée"""
    try:
        return numerator / denominator if denominator != 0 else default
    except (ZeroDivisionError, TypeError):
        return default

def generate_transaction_reference() -> str:
    """Générer une référence de transaction unique"""
    import uuid
    import datetime
    timestamp = datetime.datetime.now().strftime('%Y%m%d%H%M%S')
    unique_id = str(uuid.uuid4())[:8].upper()
    return f"TXN-{timestamp}-{unique_id}"

def mask_sensitive_data(data: str, visible_chars: int = 4) -> str:
    """Masquer les données sensibles (IBAN, numéro de téléphone)"""
    if not data or len(data) <= visible_chars:
        return data
    masked_length = len(data) - visible_chars
    return '*' * masked_length + data[-visible_chars:]

def validate_iban(iban: str) -> bool:
    """Validation basique d'un IBAN"""
    # Vérification du format de base
    iban = iban.replace(' ', '').upper()
    if not re.match(r'^[A-Z]{2}\d{2}[A-Z0-9]{1,30}$', iban):
        return False
    # Ici on pourrait ajouter une validation complète avec l'algorithme IBAN
    return True

def validate_phone_number(phone: str, country_code: Optional[str] = None) -> bool:
    """Validation basique d'un numéro de téléphone"""
    # Supprimer les espaces et tirets
    phone = re.sub(r'[\s\-]', '', phone)

    # Pattern international basique
    if re.match(r'^\+\d{10,15}$', phone):
        return True

    # Pattern local (pour la France par exemple)
    if re.match(r'^\d{10}$', phone):
        return True

    return False

def log_api_request(endpoint: str, method: str, ip: str, user_id: Optional[int] = None):
    """Logger les requêtes API pour l'audit"""
    logger.info(f"API Request: {method} {endpoint} - IP: {ip} - User: {user_id or 'Anonymous'}")

def log_api_error(endpoint: str, error: str, ip: str):
    """Logger les erreurs API"""
    logger.error(f"API Error: {endpoint} - Error: {error} - IP: {ip}")

def get_client_ip(request) -> str:
    """Récupérer l'adresse IP du client depuis la requête Flask"""
    if request.headers.get('X-Forwarded-For'):
        return request.headers.get('X-Forwarded-For').split(',')[0].strip()
    return request.remote_addr or 'unknown'