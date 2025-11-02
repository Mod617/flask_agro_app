# clean_plant_numbers.py

from app import create_app
from models.plant_data_model import PlantData
from models.database import db

def clean_plant_numbers():
    """
    Convertit tous les plant_number en entier (1,2,3...),
    même s'ils ont été enregistrés avec 'P' ou en string.
    """
    app = create_app()  # on crée l'app Flask
    with app.app_context():
        plants = PlantData.query.all()
        count = 0

        for p in plants:
            try:
                original = p.plant_number
                # Convertit 'P6', '6', ou 6 en entier 6
                p.plant_number = int(str(original).replace("P", ""))
                count += 1
            except Exception as e:
                print(f"Erreur avec plant {p.id}: {e}")

        db.session.commit()
        print(f"✅ Nettoyage terminé : {count} plantes corrigées.")

if __name__ == "__main__":
    clean_plant_numbers()
