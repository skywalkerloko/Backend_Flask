import os

class Config:
    SECRET_KEY = os.environ.get("SECRET_KEY", "dev-secret-key")
    SQLALCHEMY_TRACK_MODIFICATIONS = False
    DEBUG = False
    ENV = "development"
    SQLALCHEMY_DATABASE_URI = os.environ.get("DATABASE_URL", "sqlite:///app.db")

class DevelopmentConfig(Config):
    DEBUG = True
    ENV = "development"
    SECRET_KEY = "dev-secret-key"
    SQLALCHEMY_DATABASE_URI = "sqlite:///app.db"

class ProductionConfig(Config):
    DEBUG = False
    ENV = "production"
    SECRET_KEY = "super-secret-key"
    SQLALCHEMY_DATABASE_URI = "postgresql://myappuser:minha_senha_segura@localhost/myappdb"
