import os
import pickle
import pandas as pd
from sklearn.linear_model import LinearRegression
from sklearn.model_selection import train_test_split

# Ajusta la ruta si ejecutas este script desde ./notebooks o desde la raiz
CSV_PATH = "housing.csv"
MODEL_OUTPUT = "../api/models/model.pkl" if os.path.basename(os.getcwd()) == "notebooks" else "api/models/model.pkl"

df = pd.read_csv(CSV_PATH)

features = ["surface", "bedrooms", "restrooms"]
target = "price"
data = df[features + [target]].dropna()

X = data[features]
y = data[target]

X_train, X_test, y_train, y_test = train_test_split(
    X, y, test_size=0.2, random_state=42
)

model = LinearRegression()
model.fit(X_train, y_train)

os.makedirs(os.path.dirname(MODEL_OUTPUT), exist_ok=True)
with open(MODEL_OUTPUT, "wb") as f:
    pickle.dump(model, f)

print(f"Modelo guardado correctamente en {MODEL_OUTPUT}")
