# app.py

from flask import Flask
from config import SECRET_KEY, SQLALCHEMY_DATABASE_URI, SQLALCHEMY_TRACK_MODIFICATIONS
from models.database import db
from routes.auth_routes import auth_bp
from routes.repetition_routes import repetition_bp
from routes.data_routes import data_bp
from routes.excel_routes import excel_bp
from flask_migrate import Migrate
import os

def create_app():
    app = Flask(__name__)

    # Configuration Flask
    app.config["SECRET_KEY"] = SECRET_KEY
    app.config["SQLALCHEMY_DATABASE_URI"] = SQLALCHEMY_DATABASE_URI
    app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = SQLALCHEMY_TRACK_MODIFICATIONS

    # Initialisation de la base de données
    db.init_app(app)

    # Initialisation de Flask-Migrate
    migrate = Migrate(app, db)

    # Création des dossiers nécessaires
    os.makedirs("instance", exist_ok=True)

    # Enregistrement des Blueprints
    app.register_blueprint(auth_bp)
    app.register_blueprint(repetition_bp)
    app.register_blueprint(data_bp)
    app.register_blueprint(excel_bp)

    @app.route("/")
    def index():
        return "<h2>Bienvenue sur l'application Agro-Data</h2><p><a href='/login'>Se connecter</a></p>"

    return app

if __name__ == "__main__":
    app = create_app()
    with app.app_context():
        db.create_all()
    app.run(debug=True)
