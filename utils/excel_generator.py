# utils/excel_generator.py

import os
from openpyxl import Workbook
from openpyxl.styles import Font, Alignment, Border, Side
from models.plant_data_model import PlantData
from config import EXCEL_FOLDER


def generate_excel(repetition_id, repetition_name):
    # Récupération des données depuis la DB
    data = (
        PlantData.query.filter_by(repetition_id=repetition_id)
        .order_by(PlantData.genotype, PlantData.plant_number.asc())
        .all()
    )
    if not data:
        return None

    # Création du classeur Excel
    wb = Workbook()
    ws = wb.active
    ws.title = "Data P1-P5"

    # Styles
    bold_font = Font(bold=True)
    center_align = Alignment(horizontal="center", vertical="center", wrap_text=True)
    thin_border = Border(
        left=Side(style="thin"),
        right=Side(style="thin"),
        top=Side(style="thin"),
        bottom=Side(style="thin"),
    )

    # En-têtes avec nouveaux champs
    headers = [
        "Genotype", "Location", "Plants Number",
        "Plant height (cm)", "Stem girth (cm)", "Number of leaf",
        "Leaf length (cm)", "Leaf width (cm)", "Leaf area (cm²)",
        "Petiole length (cm)", "Length of Branches (cm)",
        "Number of Branches", "Petiole thickness (mm)",
        # Champs facultatifs
        "Leaf yield per plot (Kg)",
        "Leaf yield tagged plants (Kg)",
        "Edible biomass (Kg)",
        "Perimeter weight (Kg)",
        "Perimeter plants (Nb)",
        "Moisture content (%)",
        "Dry weight (Kg/ha)"
    ]
    ws.append(headers)

    # Appliquer style aux en-têtes
    for col in range(1, len(headers) + 1):
        cell = ws.cell(row=1, column=col)
        cell.font = bold_font
        cell.alignment = center_align
        cell.border = thin_border

    # Grouper par génotype
    genotype_groups = {}
    for plant in data:
        genotype_groups.setdefault(plant.genotype, []).append(plant)

    # Remplir avec les données triées correctement
    for genotype, plants in genotype_groups.items():
        # ⚡ Correction : tri robuste sur plant_number
        plants.sort(
            key=lambda p: int(p.plant_number) if str(p.plant_number).isdigit() else 999
        )

        for plant in plants:
            plant_number_str = f"P{plant.plant_number}"

            row_data = [
                plant.genotype,
                getattr(plant, "location", ""),  # sécurité si "location" n'existe pas
                plant_number_str,
                plant.plant_height,
                plant.stem_girth,
                plant.number_of_leaf,
                plant.leaf_length,
                plant.leaf_width,
                plant.leaf_area,
                plant.petiole_length,
                plant.branch_length,
                plant.number_of_branches,
                plant.petiole_thickness,
                getattr(plant, "leaf_yield_plot", None),
                getattr(plant, "leaf_yield_tagged", None),
                getattr(plant, "edible_biomass", None),
                getattr(plant, "perimeter_weight", None),
                getattr(plant, "perimeter_plants", None),
                getattr(plant, "moisture_content", None),
                getattr(plant, "dry_weight", None),
            ]
            ws.append(row_data)

        ws.append([])  # ligne vide entre génotypes

    # Appliquer bordures et alignement aux données
    for row in ws.iter_rows(min_row=2, max_row=ws.max_row):
        for cell in row:
            cell.alignment = center_align
            cell.border = thin_border

    # Sauvegarde du fichier
    os.makedirs(EXCEL_FOLDER, exist_ok=True)
    file_path = os.path.join(EXCEL_FOLDER, f"{repetition_name}_P1_P5.xlsx")
    wb.save(file_path)
    return file_path
