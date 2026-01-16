import pytest
from app import create_app
from app.models.models import db

@pytest.fixture
def app():
    """Fixture pour créer l'application de test"""
    app = create_app()
    app.config['TESTING'] = True
    app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///:memory:'

    with app.app_context():
        db.create_all()
        yield app
        db.drop_all()

@pytest.fixture
def client(app):
    """Fixture pour le client de test"""
    return app.test_client()

def test_health_check(client):
    """Test du endpoint de santé"""
    response = client.get('/health')
    assert response.status_code == 200
    assert response.get_json() == {'status': 'healthy'}

def test_index(client):
    """Test de la route index"""
    response = client.get('/')
    assert response.status_code == 200
    data = response.get_json()
    assert 'message' in data
    assert 'FinTech API' in data['message']

def test_calculate_fees(client):
    """Test du calcul des frais"""
    response = client.post('/api/v1/public/calculate-fees',
                          json={'amount': 1000})
    assert response.status_code == 200
    data = response.get_json()
    assert data['success'] == True
    assert 'data' in data
    assert data['data']['fees'] == 25.0  # 2.5% de 1000

def test_calculate_fees_invalid_amount(client):
    """Test du calcul avec montant invalide"""
    response = client.post('/api/v1/public/calculate-fees',
                          json={'amount': -100})
    assert response.status_code == 400

def test_countries_endpoint(client):
    """Test de récupération des pays"""
    response = client.get('/api/v1/public/countries')
    assert response.status_code == 200
    data = response.get_json()
    assert data['success'] == True
    assert 'data' in data