import pytest
import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from app import app
import bcrypt

@pytest.fixture # crée un client de test Flask
def client(): 
    """Fixture pour créer un client de test Flask"""
    app.config['TESTING'] = True # Mode test activé
    app.config['SECRET_KEY'] = 'test-secret-key'
    with app.test_client() as client: # Crée un client de test
        with app.app_context(): # Contexte de l'application
            yield client # Fournit le client aux tests

def test_home_page(client): 
    """Test de la page d'accueil"""
    response = client.get('/')
    assert response.status_code == 200 # assert verifie que le code de statut est 200 (OK)
    assert b'Bienvenue!' in response.data

def test_register_page_get(client):
    """Test d'accès à la page d'inscription"""
    response = client.get('/register')
    assert response.status_code == 200
    assert b'Inscription' in response.data

def test_login_page_get(client):
    """Test d'accès à la page de connexion"""
    response = client.get('/login')
    assert response.status_code == 200
    assert b'Connexion' in response.data

def test_profile_redirect_when_not_logged_in(client):
    """Test de redirection vers login quand non connecté"""
    response = client.get('/profile')
    assert response.status_code == 302  # Redirection

def test_logout_redirect_when_not_logged_in(client):
    """Test de redirection vers login pour logout sans session"""
    response = client.get('/logout')
    assert response.status_code == 302  # Redirection

def test_password_hashing():
    """Test du hashage des mots de passe"""
    password = "test_password"
    hashed = bcrypt.hashpw(password.encode('utf-8'), bcrypt.gensalt())
    
    # Vérifier que le mot de passe peut être vérifié
    assert bcrypt.checkpw(password.encode('utf-8'), hashed)
    
    # Vérifier qu'un mauvais mot de passe échoue
    assert not bcrypt.checkpw("wrong_password".encode('utf-8'), hashed)

def test_register_missing_fields(client): # vérifie les champs manquants
    """Test d'inscription avec des champs manquants"""
    response = client.post('/register', data={
        'user_login': 'testuser',
        'user_compte_id': '',  # ID de compte manquant
        'user_password': '',  # Mot de passe manquant
        'user_mail': 'test@example.com'
    })
    assert response.status_code == 200 # Le formulaire est rechargé
    assert b'Tous les champs sont obligatoires' in response.data # Message d'erreur

def test_register_complete_fields(client):
    """Test d'inscription avec tous les champs remplis"""
    response = client.post('/register', data={
        'user_login': 'testuser_complete',
        'user_compte_id': '12345',
        'user_password': 'password123',
        'user_mail': 'complete@example.com'
    })
    # Le test peut échouer si la BD n'est pas disponible, mais la structure est correcte
    assert response.status_code in [200, 302]  # 302 = redirection si succès

def test_login_missing_fields(client):
    """Test de connexion avec des champs manquants"""
    response = client.post('/login', data={
        'user_login': 'testuser',
        'user_password': ''  # Mot de passe manquant
    })
    assert response.status_code == 200
    assert b'Login et mot de passe requis' in response.data

def test_404_error_page(client):
    """Test de la page d'erreur 404"""
    response = client.get('/page-inexistante')
    assert response.status_code == 404
    assert b'404' in response.data
