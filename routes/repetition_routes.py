# routes/repetition_routes.py

from flask import Blueprint, render_template, request, redirect, url_for, flash, session
from models.repetition_model import Repetition
from models.plant_data_model import PlantData  # ✅ import des données de plantes
from models.database import db

repetition_bp = Blueprint("repetition", __name__)

# Middleware pour vérifier la connexion
def login_required(func):
    from functools import wraps

    @wraps(func)
    def wrapper(*args, **kwargs):
        if not session.get("logged_in"):
            flash("Veuillez vous connecter pour accéder à cette page.", "warning")
            return redirect(url_for("auth.login"))
        return func(*args, **kwargs)
    return wrapper


@repetition_bp.route("/repetition", methods=["GET", "POST"])
@login_required
def select_repetition():
    if request.method == "POST":
        repetition_name = request.form.get("repetition_name", "").strip()

        if not repetition_name:
            flash("Le nom de la répétition est obligatoire.", "danger")
            repetitions = Repetition.query.all()
            return render_template("repetition.html", repetitions=repetitions)

        # Vérifier si la répétition existe déjà
        existing = Repetition.query.filter_by(name=repetition_name).first()
        if existing:
            repetition_id = existing.id
        else:
            new_repetition = Repetition(name=repetition_name)
            db.session.add(new_repetition)
            db.session.commit()
            repetition_id = new_repetition.id

        # Stocker dans la session
        session["repetition_id"] = repetition_id
        session["repetition_name"] = repetition_name

        return redirect(url_for("data.data_entry"))

    repetitions = Repetition.query.all()
    return render_template("repetition.html", repetitions=repetitions)


@repetition_bp.route("/repetition/use/<int:repetition_id>", methods=["GET"])
@login_required
def use_existing_repetition(repetition_id):
    """Permet d'utiliser une répétition déjà créée"""
    repetition = Repetition.query.get_or_404(repetition_id)

    # Stocker dans la session
    session["repetition_id"] = repetition.id
    session["repetition_name"] = repetition.name

    flash(f"La répétition '{repetition.name}' a été sélectionnée.", "success")
    return redirect(url_for("data.data_entry"))


@repetition_bp.route("/repetition/delete/<int:repetition_id>", methods=["POST"])
@login_required
def delete_repetition(repetition_id):
    """Supprime une répétition spécifique"""
    repetition = Repetition.query.get_or_404(repetition_id)
    db.session.delete(repetition)
    db.session.commit()
    flash(f"La répétition '{repetition.name}' a été supprimée avec succès.", "success")
    return redirect(url_for("repetition.select_repetition"))


@repetition_bp.route("/repetition/delete_all", methods=["POST"])
@login_required
def delete_all_data():
    """⚠️ Supprime toutes les répétitions ET toutes les données associées"""
    try:
        # Supprimer d'abord les données des plantes
        PlantData.query.delete()
        # Puis les répétitions
        Repetition.query.delete()
        db.session.commit()
        flash("Toutes les données ont été supprimées avec succès.", "success")
    except Exception as e:
        db.session.rollback()
        flash(f"Erreur lors de la suppression des données : {str(e)}", "danger")

    return redirect(url_for("repetition.select_repetition"))
