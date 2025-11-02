# models/repetition_model.py

from models.database import db
from datetime import datetime

class Repetition(db.Model):
    __tablename__ = "repetitions"

    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False, unique=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    def __repr__(self):
        return f"<Repetition {self.name}>"

    def to_dict(self):
        """Retourne un dictionnaire représentant la répétition."""
        return {
            "id": self.id,
            "name": self.name,
            "created_at": self.created_at.strftime("%Y-%m-%d %H:%M:%S")
        }

    def delete(self):
        """Supprime la répétition de la base de données."""
        db.session.delete(self)
        db.session.commit()
