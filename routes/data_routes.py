# routes/data_routes.py

import random
from flask import Blueprint, render_template, request, redirect, url_for, flash, session
from models.database import db
from models.plant_data_model import PlantData
from utils.validators import calculate_leaf_area

data_bp = Blueprint("data", __name__)

# Vérification connexion
def login_required(func):
    from functools import wraps
    @wraps(func)
    def wrapper(*args, **kwargs):
        if not session.get("logged_in"):
            flash("Veuillez vous connecter pour accéder à cette page.", "warning")
            return redirect(url_for("auth.login"))
        return func(*args, **kwargs)
    return wrapper


@data_bp.route("/data-entry", methods=["GET", "POST"])
@login_required
def data_entry():
    repetition_id = session.get("repetition_id")
    repetition_name = session.get("repetition_name")

    if not repetition_id:
        flash("Veuillez d'abord sélectionner une répétition.", "danger")
        return redirect(url_for("repetition.select_repetition"))

    if request.method == "POST":
        genotype = request.form.get("genotype", "").strip()

        if not genotype:
            flash("Le nom du génotype est obligatoire.", "danger")
            return render_template("data_entry.html", repetition_name=repetition_name)

        # Mode génération automatique
        auto_generate = request.form.get("auto_generate") == "1"

        for p in range(1, 6):
            if auto_generate:
                plant_height = round(random.uniform(50, 200), 2)  # cm
                stem_girth = round(random.uniform(2, 8), 2)  # cm
                number_of_leaf = random.randint(5, 30)
                leaf_length = round(random.uniform(10, 40), 2)  # cm
                leaf_width = round(random.uniform(5, 20), 2)  # cm
                petiole_length = round(random.uniform(2, 10), 2)  # cm
                branch_length = round(random.uniform(10, 100), 2)  # cm
                number_of_branches = random.randint(0, 10)
                petiole_thickness = round(random.uniform(1, 5), 2)  # mm

                # Nouveaux champs (valeurs aléatoires juste si auto_generate)
                leaf_yield_plot = round(random.uniform(1, 5), 2)  # Kg
                leaf_yield_tagged = round(random.uniform(0.5, 2), 2)  # Kg
                edible_biomass = round(random.uniform(1, 5), 2)  # Kg
                perimeter_weight = round(random.uniform(1, 10), 2)  # Kg
                perimeter_plants = random.randint(10, 100)  # nombre
                moisture_content = round(random.uniform(60, 90), 2)  # %
                dry_weight = round(random.uniform(500, 5000), 2)  # Kg/ha

            else:
                plant_height = request.form.get(f"P{p}_height")
                stem_girth = request.form.get(f"P{p}_girth")
                number_of_leaf = request.form.get(f"P{p}_leaf_count")
                leaf_length = request.form.get(f"P{p}_leaf_lengths")
                leaf_width = request.form.get(f"P{p}_leaf_widths")
                petiole_length = request.form.get(f"P{p}_petiole_lengths")
                branch_length = request.form.get(f"P{p}_branch_lengths")
                number_of_branches = request.form.get(f"P{p}_branch_count")
                petiole_thickness = request.form.get(f"P{p}_petiole_thicknesses")

                # Nouveaux champs (facultatifs)
                leaf_yield_plot = request.form.get(f"P{p}_leaf_yield_plot") or None
                leaf_yield_tagged = request.form.get(f"P{p}_leaf_yield_tagged") or None
                edible_biomass = request.form.get(f"P{p}_edible_biomass") or None
                perimeter_weight = request.form.get(f"P{p}_perimeter_weight") or None
                perimeter_plants = request.form.get(f"P{p}_perimeter_plants") or None
                moisture_content = request.form.get(f"P{p}_moisture_content") or None
                dry_weight = request.form.get(f"P{p}_dry_weight") or None

            # Calcul de la surface foliaire
            leaf_area = calculate_leaf_area(leaf_length, leaf_width)

            plant_data = PlantData(
                repetition_id=repetition_id,
                genotype=genotype,
                plant_number=p,
                plant_height=plant_height,
                stem_girth=stem_girth,
                number_of_leaf=number_of_leaf,
                leaf_length=leaf_length,
                leaf_width=leaf_width,
                leaf_area=leaf_area,
                petiole_length=petiole_length,
                branch_length=branch_length,
                number_of_branches=number_of_branches,
                petiole_thickness=petiole_thickness,

                # Nouveaux champs
                leaf_yield_plot=leaf_yield_plot,
                leaf_yield_tagged=leaf_yield_tagged,
                edible_biomass=edible_biomass,
                perimeter_weight=perimeter_weight,
                perimeter_plants=perimeter_plants,
                moisture_content=moisture_content,
                dry_weight=dry_weight
            )
            db.session.add(plant_data)

        db.session.commit()

        if auto_generate:
            flash(f"Données générées automatiquement pour {genotype} ✅", "success")
        else:
            flash(f"Données enregistrées pour {genotype} ✅", "success")

        return redirect(url_for("data.data_entry"))

    return render_template("data_entry.html", repetition_name=repetition_name)
