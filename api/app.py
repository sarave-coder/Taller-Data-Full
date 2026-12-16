import json
import os
import numpy as np
import pandas as pd
from flask import Flask, jsonify, request

app = Flask(__name__)

from flask import Flask, jsonify, request
from flask_cors import CORS

app = Flask(__name__)

CORS(
    app,
    resources={
        r"/*": {
            "origins": [
                "http://localhost:5173",
                "http://127.0.0.1:5173",
            ],
            "methods": ["GET", "POST", "OPTIONS"],
            "allow_headers": ["Content-Type"],
        }
    },
)

MODEL_PATH = os.getenv("MODEL_PATH", "models/model.pkl")
COLUMNS = ["surface", "bedrooms", "restrooms"]

model = pd.read_pickle(MODEL_PATH)


def _to_list(value):
    return value if isinstance(value, list) else [value]


@app.route("/")
def home():
    return jsonify({"message": "Welcome to the housing API!"})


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

    graph = json.dumps({
        "data": [{
            "type": "bar",
            "x": [f"House {i + 1}" for i in range(len(predictions))],
            "y": predictions,
        }],
        "layout": {
            "title": {"text": "Housing Price Prediction"},
            "xaxis": {"title": {"text": "House"}},
            "yaxis": {"title": {"text": "Price"}},
            "showlegend": False,
        },
    })

    return jsonify({
        "prediction": predictions,
        "graph": graph,
    })


if __name__ == "__main__":
    app.run(debug=True, host="0.0.0.0", port=5000)
