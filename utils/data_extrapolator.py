# utils/data_extrapolator.py

import os
import random
from statistics import mean
from openpyxl import Workbook
from openpyxl.styles import Font, Alignment, Border, Side

from models.plant_data_model import PlantData
from models.database import db
from config import EXCEL_FOLDER
from utils.validators import calculate_leaf_area


def ensure_p1_to_p10_in_db(repetition_id):
    """
    Vérifie et complète en base les plantes P1..P10 pour chaque génotype.
    Les manquantes (P6..P10) sont extrapolées à partir des existantes (P1..P5).
    Retourne le nombre de plantes créées.
    """
    plants = (
        PlantData.query
        .filter_by(repetition_id=repetition_id)
        .order_by(PlantData.genotype, PlantData.plant_number)
        .all()
    )
    if not plants:
        return 0

    groups = {}
    for p in plants:
        groups.setdefault(p.genotype, []).append(p)

    created = 0

    def _to_num(pn):
        """Convertit P1, P2... en int (1, 2...)"""
        s = str(pn)
        if s.upper().startswith("P"):
            s = s[1:]
        try:
            return int(s)
        except ValueError:
            return None

    def _safe_mean(vals):
        nums = [v for v in vals if v is not None]
        return mean(nums) if nums else None

    def _to_list(values_str):
        if values_str is None:
            return []
        items = [v.strip() for v in str(values_str).split(",") if v.strip() != ""]
        out = []
        for v in items:
            try:
                out.append(float(v))
            except ValueError:
                pass
        return out

    def _vary_list(values):
        if not values:
            return []
        return [round(v * random.uniform(0.9, 1.1), 2) for v in values]

    for genotype, plist in groups.items():
        by_num = {_to_num(p.plant_number): p for p in plist}
        src = [p for n, p in by_num.items() if n and n <= 5] or list(by_num.values())
        if not src:
            continue

        avg_height   = _safe_mean([p.plant_height for p in src])
        avg_girth    = _safe_mean([p.stem_girth for p in src])
        avg_leaf_num = _safe_mean([p.number_of_leaf for p in src])
        avg_branch   = _safe_mean([p.number_of_branches for p in src])

        tpl = src[0]
        len_tpl  = _to_list(tpl.leaf_length)
        wid_tpl  = _to_list(tpl.leaf_width)
        plen_tpl = _to_list(tpl.petiole_length)
        blen_tpl = _to_list(tpl.branch_length)
        pthk_tpl = _to_list(tpl.petiole_thickness)

        existing = {n for n in by_num.keys() if n}

        # ✅ on force la création dans l’ordre P1 → P10
        for n in range(1, 11):
            if n in existing:
                continue

            height = round(avg_height * random.uniform(0.9, 1.1), 2) if avg_height else None
            girth  = round(avg_girth  * random.uniform(0.9, 1.1), 2) if avg_girth  else None
            lnum   = int(round(avg_leaf_num * random.uniform(0.9, 1.1))) if avg_leaf_num else None
            bnum   = int(round(avg_branch   * random.uniform(0.9, 1.1))) if avg_branch   else None

            L = _vary_list(len_tpl)
            W = _vary_list(wid_tpl)
            A = calculate_leaf_area(L, W) if L and W else None
            PL = _vary_list(plen_tpl)
            BL = _vary_list(blen_tpl)
            PT = _vary_list(pthk_tpl)

            newp = PlantData(
                repetition_id=repetition_id,
                genotype=genotype,
                plant_number=n,  # ✅ toujours bien numéroté P1..P10
                plant_height=height,
                stem_girth=girth,
                number_of_leaf=lnum,
                leaf_length=",".join(map(str, L)) if L else None,
                leaf_width=",".join(map(str, W)) if W else None,
                leaf_area=A,
                petiole_length=",".join(map(str, PL)) if PL else None,
                branch_length=",".join(map(str, BL)) if BL else None,
                number_of_branches=bnum,
                petiole_thickness=",".join(map(str, PT)) if PT else None,
            )
            db.session.add(newp)
            created += 1

    if created:
        db.session.commit()
    return created


def extrapolate_and_generate_excel(repetition_id, repetition_name):
    """
    Extrapole les données manquantes et génère un fichier Excel avec P1..P10
    toujours dans le bon ordre.
    """
    base_data = PlantData.query.filter_by(repetition_id=repetition_id).order_by(
        PlantData.genotype, PlantData.plant_number
    ).all()
    if not base_data:
        return None

    genotype_groups = {}
    for plant in base_data:
        genotype_groups.setdefault(plant.genotype, []).append(plant)

    wb = Workbook()
    ws = wb.active
    ws.title = "Data P1-P10"

    bold_font = Font(bold=True)
    center_align = Alignment(horizontal="center", vertical="center", wrap_text=True)
    thin_border = Border(
        left=Side(style="thin"),
        right=Side(style="thin"),
        top=Side(style="thin"),
        bottom=Side(style="thin"),
    )

    headers = [
        "Genotype", "Location", "Plants Number",
        "Plant height (cm)", "Stem girth (cm)", "Number of leaf",
        "Leaf length (cm)", "Leaf width (cm)", "Leaf area (cm²)",
        "Petiole length (cm)", "Length of Branches (cm)",
        "Number of Branches", "Petiole thickness (mm)",
        "Leaf yield per plot (Kg)", "Leaf yield tagged plants (Kg)",
        "Edible biomass (Kg)", "Perimeter weight (Kg)",
        "Perimeter plants (Nb)", "Moisture content (%)",
        "Dry weight (Kg/ha)"
    ]
    ws.append(headers)

    for col in range(1, len(headers) + 1):
        cell = ws.cell(row=1, column=col)
        cell.font = bold_font
        cell.alignment = center_align
        cell.border = thin_border

    for genotype, plants in genotype_groups.items():
        # ✅ Tri robuste sur plant_number pour garantir P1 → P10
        plants_sorted = sorted(
            plants,
            key=lambda p: int(p.plant_number) if str(p.plant_number).isdigit() else 999
        )

        for plant in plants_sorted:
            ws.append([
                plant.genotype,
                getattr(plant, "location", ""),
                f"P{plant.plant_number}",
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
                plant.leaf_yield_plot,
                plant.leaf_yield_tagged,
                plant.edible_biomass,
                plant.perimeter_weight,
                plant.perimeter_plants,
                plant.moisture_content,
                plant.dry_weight,
            ])

        ws.append([])

    for row in ws.iter_rows(min_row=2, max_row=ws.max_row):
        for cell in row:
            cell.alignment = center_align
            cell.border = thin_border

    os.makedirs(EXCEL_FOLDER, exist_ok=True)
    file_path = os.path.join(EXCEL_FOLDER, f"{repetition_name}_P1_P10.xlsx")
    wb.save(file_path)
    return file_path
