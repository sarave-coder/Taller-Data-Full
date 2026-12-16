import os
import numpy as np
import pandas as pd
import plotly.express as px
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
OUTPUT_FIELDS = [
    "id",
    "title",
    "price",
    "surface",
    "bedrooms",
    "restrooms",
    "features",
    "description",
    "rent",
    "location_name",
    "is_province",
]


def _resolve_csv_path():
    env_path = os.getenv("HOUSING_CSV_PATH")
    candidates = [
        env_path,
        "data/housing.csv",
        "housing.csv",
        "../notebooks/housing.csv",
        "../../notebooks/housing.csv",
    ]
    for path in candidates:
        if path and os.path.exists(path):
            return path
    return None


model = pd.read_pickle(MODEL_PATH)

CSV_PATH = _resolve_csv_path()
df_housing = pd.read_csv(CSV_PATH) if CSV_PATH else pd.DataFrame(columns=OUTPUT_FIELDS)


def _to_list(value):
    return value if isinstance(value, list) else [value]


def _clean_record(row_dict):
    cleaned = {}
    for field in OUTPUT_FIELDS:
        val = row_dict.get(field, None)
        if val is None or (isinstance(val, float) and (np.isnan(val) or np.isinf(val))):
            cleaned[field] = None
        elif isinstance(val, (np.integer,)):
            cleaned[field] = int(val)
        elif isinstance(val, (np.floating,)):
            cleaned[field] = float(val)
        else:
            cleaned[field] = val
    return cleaned


def _find_closest_matches(s, b, r, k=3):
    if df_housing.empty:
        return []

    work = df_housing.copy()
    for col in COLUMNS:
        if col not in work.columns:
            work[col] = 0
        work[col] = pd.to_numeric(work[col], errors="coerce")

    valid = work.dropna(subset=COLUMNS)
    if valid.empty:
        return []

    # Distancia normalizada sencilla entre la vivienda consultada y el dataset
    s_scale = max(float(valid["surface"].std() or 1.0), 1.0)
    b_scale = max(float(valid["bedrooms"].std() or 1.0), 1.0)
    r_scale = max(float(valid["restrooms"].std() or 1.0), 1.0)

    dist = (
        ((valid["surface"] - s) / s_scale) ** 2
        + ((valid["bedrooms"] - b) / b_scale) ** 2
        + ((valid["restrooms"] - r) / r_scale) ** 2
    )
    top_idx = dist.nsmallest(k).index
    rows = df_housing.loc[top_idx].to_dict(orient="records")
    return [_clean_record(row) for row in rows]


@app.route("/")
def home():
    return jsonify({
        "message": "Welcome to the housing API!",
        "housing_csv_loaded": not df_housing.empty,
        "housing_csv_path": CSV_PATH,
    })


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

    matches_by_input = []
    for s, b, r, pred_price in zip(surfaces, bedrooms, restrooms, predictions):
        closest = _find_closest_matches(s, b, r, k=3)
        matches_by_input.append({
            "query": {
                "surface": s,
                "bedrooms": b,
                "restrooms": r,
                "predicted_price": pred_price,
            },
            "closest_listings": closest,
        })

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
        "matches": matches_by_input,
    })


if __name__ == "__main__":
    app.run(debug=True, host="0.0.0.0", port=5000)
