# routes/excel_routes.py

from flask import Blueprint, render_template, flash, send_file, request, redirect, url_for
import os

from models.repetition_model import Repetition
from models.plant_data_model import PlantData
from models.database import db

from utils.excel_generator import generate_excel
from utils.data_extrapolator import (
    extrapolate_and_generate_excel,
    ensure_p1_to_p10_in_db,   # NEW: on s’assure que P1..P10 existent en DB
)

excel_bp = Blueprint("excel", __name__)

# Vérification connexion
def login_required(func):
    from functools import wraps
    from flask import session, redirect, url_for
    @wraps(func)
    def wrapper(*args, **kwargs):
        if not session.get("logged_in"):
            flash("Veuillez vous connecter pour accéder à cette page.", "warning")
            return redirect(url_for("auth.login"))
        return func(*args, **kwargs)
    return wrapper


@excel_bp.route("/download", methods=["GET"])
@login_required
def download_list():
    """Liste des répétitions + actions de téléchargement et saisie par plante."""
    repetitions = Repetition.query.all()
    return render_template("download.html", repetitions=repetitions)


@excel_bp.route("/download/<int:repetition_id>/<string:mode>", methods=["GET"])
@login_required
def download_file(repetition_id, mode):
    """Téléchargement du fichier Excel pour une répétition donnée."""
    repetition = Repetition.query.get_or_404(repetition_id)
    file_path = None

    try:
        if mode == "P1_P5":
            file_path = generate_excel(repetition.id, repetition.name)
        elif mode == "P1_P10":
            file_path = extrapolate_and_generate_excel(repetition.id, repetition.name)
        else:
            flash("Mode de téléchargement invalide.", "danger")
            return render_template("download.html", repetitions=Repetition.query.all())

        if file_path and os.path.exists(file_path):
            return send_file(
                file_path,
                as_attachment=True,
                download_name=os.path.basename(file_path),
                mimetype="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"
            )
        else:
            flash("Erreur lors de la génération du fichier Excel.", "danger")
            return render_template("download.html", repetitions=Repetition.query.all())

    except Exception as e:
        flash(f"Erreur : {str(e)}", "danger")
        return render_template("download.html", repetitions=Repetition.query.all())


@excel_bp.route("/download/<int:repetition_id>/extra", methods=["GET"])
@login_required
def extra_form(repetition_id):
    """
    Formulaire de saisie des champs supplémentaires par PLANTE (P1..P10) et par génotype.
    Avant d’afficher, on crée en DB les plantes manquantes (P6..P10) par extrapolation.
    """
    repetition = Repetition.query.get_or_404(repetition_id)

    # S'assurer que P1..P10 existent en DB (création de P6..P10 si nécessaire)
    created = ensure_p1_to_p10_in_db(repetition_id)

    # Récupération et tri global
    plants = PlantData.query.filter_by(repetition_id=repetition_id).all()
    plants_sorted = sorted(
        plants,
        key=lambda p: (
            p.genotype,
            int(p.plant_number) if str(p.plant_number).isdigit() else 999
        )
    )

    # Groupement par génotype avec ordre P1 → P10 garanti
    grouped = {}
    for p in plants_sorted:
        grouped.setdefault(p.genotype, []).append(p)

    if created:
        flash(f"{created} plantes extrapolées ont été ajoutées (P6..P10).", "info")

    return render_template("extra_data.html", repetition=repetition, grouped=grouped)


@excel_bp.route("/download/<int:repetition_id>/save-extra", methods=["POST"])
@login_required
def save_extra(repetition_id):
    """
    Enregistre les 7 champs supplémentaires envoyés depuis le formulaire par plante.
    """
    plants = PlantData.query.filter_by(repetition_id=repetition_id).all()
    updated = 0

    for plant in plants:
        def _get(name):  # récupère la valeur brute
            return (request.form.get(f"p{plant.id}_{name}") or "").strip()

        def _to_float(name):
            raw = _get(name)
            if raw == "":
                return None
            try:
                return float(raw)
            except ValueError:
                return None

        def _to_int(name):
            raw = _get(name)
            if raw == "":
                return None
            try:
                return int(float(raw))
            except ValueError:
                return None

        # 7 champs facultatifs par plante
        plant.leaf_yield_plot   = _to_float("leaf_yield_plot")
        plant.leaf_yield_tagged = _to_float("leaf_yield_tagged")
        plant.edible_biomass    = _to_float("edible_biomass")
        plant.perimeter_weight  = _to_float("perimeter_weight")
        plant.perimeter_plants  = _to_int("perimeter_plants")
        plant.moisture_content  = _to_float("moisture_content")
        plant.dry_weight        = _to_float("dry_weight")

        updated += 1

    db.session.commit()
    flash(f"Données supplémentaires enregistrées pour {updated} plantes ✅", "success")
    return redirect(url_for("excel.extra_form", repetition_id=repetition_id))
