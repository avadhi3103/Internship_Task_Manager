import pytest

from app import create_app, db
from app.models import User
from tests.conftest import TestConfig, login, register


def test_register_creates_user(client):
    res = register(client)
    assert res.status_code == 201
    body = res.get_json()
    assert body['user']['username'] == 'asha'
    assert 'password' not in body['user']


def test_register_rejects_duplicates_and_missing_fields(client):
    register(client)
    assert register(client, username='other').status_code == 409          # same email
    assert register(client, email='other@example.com').status_code == 409  # same username
    res = client.post('/api/auth/register', json={'email': 'x@example.com'})
    assert res.status_code == 400


def test_login_returns_token(client):
    register(client)
    res = login(client)
    assert res.status_code == 200
    assert res.get_json()['access_token']


def test_login_with_bad_credentials_is_401(client):
    register(client)
    for res in (login(client, password='wrong-password'),
                login(client, email='nobody@example.com')):
        assert res.status_code == 401
        assert res.get_json() == {'error': 'invalid email or password'}


def test_login_missing_fields_message_only_mentions_email_and_password(client):
    res = client.post('/api/auth/login', json={'email': 'asha@example.com'})
    assert res.status_code == 400
    assert res.get_json() == {'error': 'email and password are required'}


def test_me_returns_current_user(client, alice):
    res = client.get('/api/auth/me', headers=alice)
    assert res.status_code == 200
    assert res.get_json()['email'] == 'alice@example.com'


def test_me_requires_token(client):
    assert client.get('/api/auth/me').status_code == 401


def test_me_returns_404_when_user_was_deleted(app, client, alice):
    db.session.delete(User.query.filter_by(email='alice@example.com').one())
    db.session.commit()
    res = client.get('/api/auth/me', headers=alice)
    assert res.status_code == 404


@pytest.mark.parametrize('missing', ['SECRET_KEY', 'JWT_SECRET_KEY'])
def test_app_refuses_to_start_without_secrets(missing):
    config = type('NoSecret', (TestConfig,), {missing: None})
    with pytest.raises(RuntimeError, match=missing):
        create_app(config)
