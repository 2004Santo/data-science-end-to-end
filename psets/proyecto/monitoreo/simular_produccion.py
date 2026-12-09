"""Simula la produccion del servicio con el periodo de prueba (julio de 2025 a
agosto de 2026): cada dia, al cerrar t, pide una prediccion por canton a la
API (con TestClient, sin levantar uvicorn), igual que lo haria el lote
diario. El servicio deja cada prediccion en monitoreo/predicciones.jsonl.

Desde psets/proyecto/, despues de exportar el modelo:

    python -m monitoreo.simular_produccion

Al final muestra /metricas, y guarda /deriva cada 28 dias en
monitoreo/deriva_produccion.csv.
"""

import os
from pathlib import Path

import pandas as pd
from fastapi.testclient import TestClient

CARPETA = Path(__file__).resolve().parent
RUTA_REGISTRO = CARPETA / "predicciones.jsonl"
os.environ["RUTA_REGISTRO"] = str(RUTA_REGISTRO)

from modelado.pipeline_proyecto import CORTE, DIAS_HISTORIA, leer  # noqa: E402
from servicio import api  # noqa: E402

if __name__ == "__main__":
    if api.modelo is None:
        raise SystemExit("No hay servicio/modelo.joblib: corre python -m servicio.exportar_modelo")
    RUTA_REGISTRO.unlink(missing_ok=True)
    datos = leer().sort_values(["cod_canton", "fecha"])
    ultimo_dia = datos["fecha"].max() - pd.Timedelta(days=3)   # t+3 tiene que existir para juzgarlo despues
    cliente = TestClient(api.app)
    deriva = []
    dias = pd.date_range(CORTE, ultimo_dia, freq="D")
    historias = {canton: tabla.set_index("fecha") for canton, tabla in datos.groupby("cod_canton")}
    for numero, dia in enumerate(dias, start=1):
        for canton, tabla in historias.items():
            ventana = tabla.loc[dia - pd.Timedelta(days=DIAS_HISTORIA - 1): dia]
            consulta = {
                "cod_canton": canton,
                "cod_provincia": tabla["cod_provincia"].iloc[0],
                "fecha": dia.date().isoformat(),
                "es_feriado_t3": bool(ventana["es_feriado_t3"].iloc[-1]),
                "conteos": ventana["n_emergencias"].astype(float).tolist(),
            }
            cliente.post("/predecir", json=consulta)
        if numero % 28 == 0:
            estado = cliente.get("/deriva").json()
            deriva.append({"hasta": dia.date(), **{f"psi_{k}": v for k, v in estado.get("psi", {}).items()},
                           "alerta": estado.get("alerta")})
    pd.DataFrame(deriva).to_csv(CARPETA / "deriva_produccion.csv", index=False)
    print(f"{len(dias)} dias x {len(historias)} cantones enviados al servicio (version {api.version_modelo})")
    print("Metricas del sistema:", cliente.get("/metricas").json())
    print("Deriva cada 28 dias:")
    print(pd.DataFrame(deriva).to_string(index=False))
