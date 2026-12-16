import json
from pathlib import Path

# Directorio de la API
BASE_DIR = Path(__file__).resolve().parent

# Ruta de los metadatos del modelo
METADATA_PATH = BASE_DIR / "models" / "model_metadata.json"

# Archivo de dependencias de salida
OUTPUT_PATH = BASE_DIR / "requirements-model.txt"

if not METADATA_PATH.is_file():
    raise FileNotFoundError(
        f"No se encuentran los metadatos: {METADATA_PATH}"
    )

with METADATA_PATH.open("r", encoding="utf-8") as archivo:
    metadata = json.load(archivo)

dependencias = {
    "scikit-learn": metadata["sklearn_version"],
    "numpy": metadata["numpy_version"],
    "pandas": metadata["pandas_version"],
}

contenido = "\n".join(
    f"{nombre}=={version}"
    for nombre, version in dependencias.items()
)

OUTPUT_PATH.write_text(
    contenido + "\n",
    encoding="utf-8"
)

print("Dependencias generadas correctamente:")
print(contenido)
print(f"\nArchivo generado: {OUTPUT_PATH}")
