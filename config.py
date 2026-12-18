import os
from dotenv import load_dotenv

load_dotenv()


class Config:
    # No fallbacks: create_app() refuses to start if either secret is missing,
    # so a deployment can never silently run with a well-known default key.
    SECRET_KEY = os.environ.get('SECRET_KEY')
    JWT_SECRET_KEY = os.environ.get('JWT_SECRET_KEY')
    SQLALCHEMY_DATABASE_URI = os.environ.get('DATABASE_URL')
    SQLALCHEMY_TRACK_MODIFICATIONS = False


REQUIRED_SETTINGS = ('SECRET_KEY', 'JWT_SECRET_KEY')
