"""Entrena el modelo final del proyecto (gradient boosting, Semana 11), mide
su AP y su costo en la prueba temporal, y lo registra como una version nueva
de "ecu911-alta-demanda" en el registro de MLflow.

Desde psets/proyecto/, con MLflow levantado (MLFLOW_TRACKING_URI):

    python -m servicio.registrar_modelo 100      # n_estimators
    python -m servicio.registrar_modelo 300 2    # n_estimators y max_depth

Cada corrida crea una version nueva: ninguna reemplaza a otra. Para que el
servicio la use, hay que moverle el alias con servicio/promover.py.
"""

import hashlib
import logging
import sys

import mlflow
import mlflow.sklearn
from sklearn.ensemble import GradientBoostingClassifier
from sklearn.metrics import average_precision_score
from sklearn.pipeline import Pipeline

from modelado.pipeline_proyecto import (
    CATEGORICAS, CORTE, NUMERICAS, RUTA_DATOS, UMBRAL, YA_LISTAS,
    cargar_y_dividir, construir_preparacion, costo_por_100,
)

logging.getLogger("mlflow").setLevel(logging.ERROR)

NOMBRE = "ecu911-alta-demanda"
EXPERIMENTO = "ecu911-alta-demanda-registro"


def huella(ruta):
    with open(ruta, "rb") as archivo:
        return hashlib.md5(archivo.read()).hexdigest()[:12]


def entrenar(n_estimators=100, max_depth=3):
    X_ent, X_prueba, y_ent, y_prueba = cargar_y_dividir()
    modelo = Pipeline([
        ("preparar", construir_preparacion()),
        ("modelo", GradientBoostingClassifier(n_estimators=n_estimators, max_depth=max_depth, random_state=42)),
    ])
    modelo.fit(X_ent, y_ent)
    probabilidad = modelo.predict_proba(X_prueba)[:, 1]
    metricas = {
        "ap_prueba": average_precision_score(y_prueba, probabilidad),
        "costo_por_100_prueba": costo_por_100(y_prueba, probabilidad >= UMBRAL),
        "costo_por_100_sin_modelo": costo_por_100(y_prueba, probabilidad > 1),
        "recall_prueba": float(((probabilidad >= UMBRAL) & (y_prueba == 1)).sum() / (y_prueba == 1).sum()),
        "tasa_alertas_prueba": float((probabilidad >= UMBRAL).mean()),
    }
    parametros = {
        "n_estimators": n_estimators, "max_depth": max_depth, "umbral": UMBRAL,
        "fecha_corte": str(CORTE.date()), "huella_datos": huella(RUTA_DATOS),
        "filas_entrenamiento": len(X_ent), "filas_prueba": len(X_prueba),
        "columnas": ", ".join(NUMERICAS + CATEGORICAS + YA_LISTAS),
    }
    return modelo, parametros, metricas


if __name__ == "__main__":
    n_estimators = int(sys.argv[1]) if len(sys.argv) > 1 else 100
    max_depth = int(sys.argv[2]) if len(sys.argv) > 2 else 3
    modelo, parametros, metricas = entrenar(n_estimators, max_depth)

    mlflow.set_experiment(EXPERIMENTO)
    with mlflow.start_run(run_name=f"gb-{n_estimators}-{max_depth}"):
        mlflow.log_params(parametros)
        mlflow.log_metrics(metricas)
        info = mlflow.sklearn.log_model(modelo, "modelo", registered_model_name=NOMBRE)

    version = info.registered_model_version
    mlflow.MlflowClient().set_model_version_tag(NOMBRE, str(version), "umbral", str(UMBRAL))
    print(f"Version {version} de {NOMBRE}: gradient boosting n_estimators={n_estimators}, max_depth={max_depth}, "
          f"AP {metricas['ap_prueba']:.4f}, costo por 100 {metricas['costo_por_100_prueba']} "
          f"(sin modelo {metricas['costo_por_100_sin_modelo']})")
