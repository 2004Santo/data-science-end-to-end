"""Exporta la version del modelo con el alias "produccion" a
servicio/modelo.joblib, y su numero a servicio/modelo_version.txt.

Desde psets/proyecto/, con MLflow levantado:

    python -m servicio.exportar_modelo

Ninguno de los dos archivos se sube a git (*.joblib y modelo_version.txt estan
en .gitignore): se regeneran con este script. La imagen de Docker los copia
adentro, asi el contenedor no necesita llegar al servidor de MLflow.
(En la Semana 12 exportaba la corrida final por su run_id; desde la Semana 13
exporta lo que diga el alias.)
"""

import logging
from pathlib import Path

import joblib
import mlflow.sklearn
from mlflow import MlflowClient

logging.getLogger("mlflow").setLevel(logging.ERROR)

NOMBRE = "ecu911-alta-demanda"
ALIAS = "produccion"
CARPETA = Path(__file__).resolve().parent

if __name__ == "__main__":
    version = MlflowClient().get_model_version_by_alias(NOMBRE, ALIAS)
    modelo = mlflow.sklearn.load_model(f"models:/{NOMBRE}/{version.version}")
    joblib.dump(modelo, CARPETA / "modelo.joblib")
    (CARPETA / "modelo_version.txt").write_text(f"{version.version}\n")
    print(f"{NOMBRE}@{ALIAS} = version {version.version} (corrida {version.run_id[:12]}) "
          f"exportada a {CARPETA / 'modelo.joblib'}")
