# models/plant_data_model.py

from models.database import db
from datetime import datetime

class PlantData(db.Model):
    __tablename__ = "plant_data"

    id = db.Column(db.Integer, primary_key=True)
    repetition_id = db.Column(db.Integer, db.ForeignKey("repetitions.id"), nullable=False)
    genotype = db.Column(db.String(100), nullable=False)
    plant_number = db.Column(db.Integer, nullable=False)  # Exemple : 1, 2, 3... (on formate en "P1" à l'export)

    # Données agronomiques de base
    plant_height = db.Column(db.Float)   # cm
    stem_girth = db.Column(db.Float)     # cm
    number_of_leaf = db.Column(db.Integer)
    leaf_length = db.Column(db.String(50))      # Trois valeurs séparées par virgules
    leaf_width = db.Column(db.String(50))       # Trois valeurs séparées par virgules
    leaf_area = db.Column(db.String(50))        # Trois valeurs calculées (string)
    petiole_length = db.Column(db.String(50))   # Trois valeurs
    branch_length = db.Column(db.String(50))    # Jusqu'à 3 valeurs
    number_of_branches = db.Column(db.Integer)
    petiole_thickness = db.Column(db.String(50)) # Trois valeurs

    # Nouveaux champs facultatifs
    leaf_yield_plot = db.Column(db.Float)       # Kg
    leaf_yield_tagged = db.Column(db.Float)     # Kg
    edible_biomass = db.Column(db.Float)        # Kg
    perimeter_weight = db.Column(db.Float)      # Kg
    perimeter_plants = db.Column(db.Integer)    # nombre
    moisture_content = db.Column(db.Float)      # %
    dry_weight = db.Column(db.Float)            # Kg/ha

    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    def __repr__(self):
        return f"<PlantData {self.genotype} - P{self.plant_number}>"
