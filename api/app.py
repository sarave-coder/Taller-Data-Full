<<<<<<< HEAD
import pickle

=======
import os
>>>>>>> b1da534311ec2defae9be04db885bed98e28f292
import numpy as np
import pandas as pd
import plotly.express as px
from flask import Flask, jsonify, request
from flask_cors import CORS

app = Flask(__name__)
CORS(app)

<<<<<<< HEAD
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


=======
MODEL_PATH = os.getenv("MODEL_PATH", "models/model.pkl")
COLUMNS = ["surface", "bedrooms", "restrooms"]

model = pd.read_pickle(MODEL_PATH)


def _to_list(value):
    return value if isinstance(value, list) else [value]


>>>>>>> b1da534311ec2defae9be04db885bed98e28f292
@app.route("/")
def home():
    return jsonify({"message": "Welcome to the housing API!"})


<<<<<<< HEAD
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
=======
@app.route("/predict", methods=["POST"])
def predict():
    data = request.get_json(force=True) or {}

    for col in COLUMNS:
        if col not in data:
            return jsonify({"error": f"Missing field: {col}"}), 400

    try:
        surfaces = [int(x) for x in _to_list(data["surface"])]
        bedrooms = [int(x) for x in _to_list(data["bedrooms"])]
        restrooms = [int(x) for x in _to_list(data["restrooms"])]
    except (TypeError, ValueError):
        return jsonify({"error": "surface, bedrooms and restrooms must contain integer values"}), 400

    if not (len(surfaces) == len(bedrooms) == len(restrooms)) or len(surfaces) == 0:
        return jsonify({
            "error": "surface, bedrooms and restrooms must be non-empty lists of equal length"
        }), 400

    input_df = pd.DataFrame(
        np.column_stack([surfaces, bedrooms, restrooms]),
        columns=COLUMNS,
    )

    raw_preds = model.predict(input_df)
    predictions = [float(p) for p in raw_preds]

    fig = px.bar(
        x=[f"House {i + 1}" for i in range(len(predictions))],
        y=predictions,
    )
    fig.update_layout(
        title="Housing Price Prediction",
        xaxis_title="House",
        yaxis_title="Price",
        showlegend=False,
    )

    return jsonify({
        "prediction": predictions,
        "graph": fig.to_json(),
>>>>>>> b1da534311ec2defae9be04db885bed98e28f292
    })


if __name__ == "__main__":
<<<<<<< HEAD
    app.run(debug=True, host="0.0.0.0")
=======
    app.run(debug=True, host="0.0.0.0", port=5000)
>>>>>>> b1da534311ec2defae9be04db885bed98e28f292
