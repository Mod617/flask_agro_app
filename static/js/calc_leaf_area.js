// Fonction pour calculer l'aire foliaire
function calculateLeafArea(lengthInputId, widthInputId, areaOutputId) {
    const lengthValues = document.getElementById(lengthInputId).value.split(',').map(v => parseFloat(v.trim()) || 0);
    const widthValues = document.getElementById(widthInputId).value.split(',').map(v => parseFloat(v.trim()) || 0);

    if (lengthValues.length !== 3 || widthValues.length !== 3) {
        document.getElementById(areaOutputId).value = "";
        return;
    }

    const areas = lengthValues.map((len, i) => (len * widthValues[i] * 0.75).toFixed(2));
    document.getElementById(areaOutputId).value = areas.join(', ');
}

// Attacher les événements aux champs
document.addEventListener("DOMContentLoaded", function () {
    const lengthInputs = document.querySelectorAll('[id^="length_leaf"]');
    const widthInputs = document.querySelectorAll('[id^="width_leaf"]');

    lengthInputs.forEach((lenInput, idx) => {
        lenInput.addEventListener("input", () => {
            calculateLeafArea(
                lenInput.id,
                widthInputs[idx].id,
                `leaf_area_${idx + 1}`
            );
        });
    });

    widthInputs.forEach((widInput, idx) => {
        widInput.addEventListener("input", () => {
            calculateLeafArea(
                lengthInputs[idx].id,
                widInput.id,
                `leaf_area_${idx + 1}`
            );
        });
    });
});
