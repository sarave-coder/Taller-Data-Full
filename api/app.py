import pickle

import numpy as np
import pandas as pd
import plotly.express as px
from flask import Flask, jsonify, request
from flask_cors import CORS

app = Flask(__name__)
CORS(app)

# Modelo entrenado en notebooks/test.ipynb (Pipeline: preprocesado + HistGradientBoosting)
with open("models/model.pkl", "rb") as f:
    model = pickle.load(f)

NUM_FIELDS = ["surface", "bedrooms", "restrooms"]
FIELDS = NUM_FIELDS + ["location_name"]
LOCATIONS = sorted(
    model.named_steps["prep"].named_transformers_["cat"].categories_[0].tolist()
)


class InputError(ValueError):
    pass


def as_list(value):
    """Acepta un valor suelto o una lista de valores."""
    return value if isinstance(value, list) else [value]


def build_input(data):
    """Valida el JSON recibido y lo convierte en el DataFrame que espera el modelo."""
    if not isinstance(data, dict):
        raise InputError("El body tiene que ser un JSON")

    missing = [f for f in FIELDS if f not in data or data[f] in ("", None, [])]
    if missing:
        raise InputError(f"Faltan campos: {', '.join(missing)}")

    columns = {f: as_list(data[f]) for f in FIELDS}
    lengths = {len(v) for v in columns.values()}
    if len(lengths) != 1:
        raise InputError("Todos los campos tienen que tener el mismo número de valores")

    for f in NUM_FIELDS:
        try:
            columns[f] = [float(v) for v in columns[f]]
        except (TypeError, ValueError):
            raise InputError(f"'{f}' tiene que ser numérico")
        if any(v <= 0 for v in columns[f]):
            raise InputError(f"'{f}' tiene que ser mayor que 0")

    unknown = sorted({loc for loc in columns["location_name"] if loc not in LOCATIONS})
    if unknown:
        raise InputError(
            f"Provincia no válida: {', '.join(map(str, unknown))}. Consulta GET /locations"
        )

    return pd.DataFrame(columns), isinstance(data["surface"], list)


def make_graph(input_df, prediction):
    labels = [
        f"{i}. {loc} · {s:.0f} m²"
        for i, (loc, s) in enumerate(zip(input_df["location_name"], input_df["surface"]), 1)
    ]
    fig = px.bar(x=labels, y=prediction, text=[f"{p:.0f} €" for p in prediction])
    fig.update_layout(
        title="Housing Price Prediction",
        xaxis_title="Vivienda",
        yaxis_title="Precio (€/mes)",
        showlegend=False,
    )
    return fig.to_json()


@app.route("/")
def home():
    return jsonify({"message": "Welcome to the housing API!"})


@app.route("/locations")
def locations():
    """Lista de provincias válidas, para el desplegable del front."""
    return jsonify({"locations": LOCATIONS})


@app.route("/predict", methods=["POST"])
def predict():
    """
    Body (un piso):
      {"surface": 80, "bedrooms": 3, "restrooms": 2, "location_name": "Bizkaia"}
    Body (varios pisos, bonus):
      {"surface": [80, 120], "bedrooms": [3, 4], "restrooms": [2, 2],
       "location_name": ["Bizkaia", "Madrid"]}
    """
    try:
        input_df, is_multiple = build_input(request.get_json(silent=True))
    except InputError as e:
        return jsonify({"error": str(e)}), 400

    prediction = [round(float(p), 2) for p in np.atleast_1d(model.predict(input_df))]

    return jsonify({
        "prediction": prediction if is_multiple else prediction[0],
        "graph": make_graph(input_df, prediction),
    })


if __name__ == "__main__":
    app.run(debug=True, host="0.0.0.0")
