from config import LEAF_AREA_COEFFICIENT

def validate_plant_form(genotype, plant_number, form_data):
    errors = []

    if not genotype:
        errors.append("Le génotype est obligatoire.")
    if not plant_number:
        errors.append("Le numéro du plant est obligatoire.")

    # Vérification numérique pour certains champs
    if form_data.get("plant_height"):
        try:
            float(form_data["plant_height"])
        except ValueError:
            errors.append("La hauteur de la plante doit être un nombre.")

    if form_data.get("stem_girth"):
        try:
            float(form_data["stem_girth"])
        except ValueError:
            errors.append("La grosseur de la tige doit être un nombre.")

    if form_data.get("number_of_leaf"):
        try:
            int(form_data["number_of_leaf"])
        except ValueError:
            errors.append("Le nombre de feuilles doit être un entier.")

    if form_data.get("number_of_branches"):
        try:
            int(form_data["number_of_branches"])
        except ValueError:
            errors.append("Le nombre de branches doit être un entier.")

    # Vérifier que les listes séparées par virgules contiennent bien des nombres
    list_fields = ["leaf_length", "leaf_width", "petiole_length", "branch_length", "petiole_thickness"]
    for field in list_fields:
        if form_data.get(field):
            values = [v.strip() for v in form_data[field].split(",") if v.strip()]
            for v in values:
                try:
                    float(v)
                except ValueError:
                    errors.append(f"Le champ '{field}' doit contenir uniquement des nombres séparés par des virgules.")

    return errors


def calculate_leaf_area(leaf_length, leaf_width):
    """
    Calcule l'aire foliaire pour trois feuilles
    - Accepte soit des chaînes "12,14,15" soit des listes [12,14,15]
    """
    try:
        if isinstance(leaf_length, str):
            lengths = [float(x.strip()) for x in leaf_length.split(",")]
        else:
            lengths = [float(x) for x in leaf_length]

        if isinstance(leaf_width, str):
            widths = [float(x.strip()) for x in leaf_width.split(",")]
        else:
            widths = [float(x) for x in leaf_width]
    except ValueError:
        return ""

    if len(lengths) != 3 or len(widths) != 3:
        return ""

    areas = [round(lengths[i] * widths[i] * LEAF_AREA_COEFFICIENT, 2) for i in range(3)]
    return ",".join(map(str, areas))
