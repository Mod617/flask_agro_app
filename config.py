# config.py

import os

# Configuration Flask
SECRET_KEY = os.environ.get("SECRET_KEY") or "cle-secrete-developpement"

# Authentification
USERNAME = "xxxxxx"
PASSWORD = "xxxxxxxxxxxx"

# Configuration de la base de données SQLite
BASE_DIR = os.path.abspath(os.path.dirname(__file__))
DATABASE_PATH = os.path.join(BASE_DIR, "instance", "agro_data.db")
SQLALCHEMY_DATABASE_URI = f"sqlite:///{DATABASE_PATH}"
SQLALCHEMY_TRACK_MODIFICATIONS = False

# Paramètres pour les fichiers Excel
EXCEL_FOLDER = os.path.join(BASE_DIR, "instance", "excel_exports")
os.makedirs(EXCEL_FOLDER, exist_ok=True)

# Paramètres agronomiques
LEAF_AREA_COEFFICIENT = 0.75
