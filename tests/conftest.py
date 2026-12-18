import pytest

from app import create_app, db
from config import Config


class TestConfig(Config):
    TESTING = True
    SECRET_KEY = 'test-secret-key'
    JWT_SECRET_KEY = 'test-jwt-secret-key-of-at-least-32-bytes'
    SQLALCHEMY_DATABASE_URI = 'sqlite://'  # in-memory
    SOCKETIO_CORS_ORIGINS = []


@pytest.fixture
def app():
    app = create_app(TestConfig)
    with app.app_context():
        db.create_all()
        yield app
        db.session.remove()
        db.drop_all()


@pytest.fixture
def client(app):
    return app.test_client()


def register(client, username='asha', email='asha@example.com', password='Tr4ck-My-Tasks!'):
    return client.post('/api/auth/register',
                       json={'username': username, 'email': email, 'password': password})


def login(client, email='asha@example.com', password='Tr4ck-My-Tasks!'):
    return client.post('/api/auth/login', json={'email': email, 'password': password})


def auth_headers(client, username, email, password='Tr4ck-My-Tasks!'):
    register(client, username, email, password)
    token = login(client, email, password).get_json()['access_token']
    return {'Authorization': f'Bearer {token}'}


@pytest.fixture
def alice(client):
    return auth_headers(client, 'alice', 'alice@example.com')


@pytest.fixture
def bob(client):
    return auth_headers(client, 'bob', 'bob@example.com')
