"""Pone el alias "produccion" en una version de "ecu911-alta-demanda".

Desde psets/proyecto/:

    python -m servicio.promover 2

Despues hay que volver a exportar (python -m servicio.exportar_modelo) y
reconstruir la imagen: el contenedor no habla con MLflow, lleva adentro el
modelo y el numero de version que se exportaron.
"""

import logging
import sys

from mlflow import MlflowClient

logging.getLogger("mlflow").setLevel(logging.ERROR)

NOMBRE = "ecu911-alta-demanda"
ALIAS = "produccion"

if __name__ == "__main__":
    version = sys.argv[1]
    cliente = MlflowClient()
    anterior = None
    try:
        anterior = cliente.get_model_version_by_alias(NOMBRE, ALIAS).version
    except Exception:
        pass
    cliente.set_registered_model_alias(NOMBRE, ALIAS, version)
    actual = cliente.get_model_version_by_alias(NOMBRE, ALIAS)
    metricas = cliente.get_run(actual.run_id).data.metrics
    print(f"{NOMBRE}@{ALIAS}: version {anterior} -> {actual.version} (corrida {actual.run_id[:12]}, "
          f"AP {metricas.get('ap_prueba', float('nan')):.4f}, costo por 100 {metricas.get('costo_por_100_prueba')})")
