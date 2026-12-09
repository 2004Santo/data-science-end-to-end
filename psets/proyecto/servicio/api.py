"""Servicio de prediccion del proyecto: alerta de alta demanda de emergencias
del ECU 911 por canton, a t+3.

Al cerrar el dia t, quien llama (el lote diario, un tablero) manda, por
canton, la fecha t, si t+3 es feriado y los conteos diarios de emergencias
de t-28 a t. El servicio calcula las features con las mismas funciones de
modelado/pipeline_proyecto.py y responde la probabilidad de que t+3 supere
el P90 del canton, si eso dispara la alerta (umbral de la Semana 11) y que
version del modelo la calculo.

Desde psets/proyecto/, despues de python -m servicio.exportar_modelo:

    uvicorn servicio.api:app --port 8000

Rutas: /salud, /predecir, /metricas (sistema, Semana 13) y /deriva (Semana 14).
Cada prediccion queda en monitoreo/predicciones.jsonl, para unirla despues
con la verdad (monitoreo/desempeno.py).
"""

import json
import os
import time
import uuid
from datetime import date, datetime, timedelta
from pathlib import Path
from typing import Annotated

import joblib
import numpy as np
from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse
from pydantic import BaseModel, Field

from modelado.pipeline_proyecto import DIAS_HISTORIA, UMBRAL, features_de_historia
from servicio.deriva import MonitorDeDeriva

CARPETA = Path(__file__).resolve().parent
RUTA_MODELO = Path(os.environ.get("RUTA_MODELO", CARPETA / "modelo.joblib"))
RUTA_VERSION = Path(os.environ.get("RUTA_VERSION", CARPETA / "modelo_version.txt"))
RUTA_REFERENCIA = Path(os.environ.get("RUTA_REFERENCIA", CARPETA / "referencia_deriva.json"))
RUTA_REGISTRO = os.environ.get("RUTA_REGISTRO", str(CARPETA.parent / "monitoreo" / "predicciones.jsonl"))

# El modelo y su version se cargan una vez, al arrancar.
modelo = None
version_modelo = None
if RUTA_MODELO.exists():
    modelo = joblib.load(RUTA_MODELO)
    version_modelo = RUTA_VERSION.read_text().strip() if RUTA_VERSION.exists() else "desconocida"

monitor = None
if RUTA_REFERENCIA.exists():
    referencia = json.loads(RUTA_REFERENCIA.read_text())
    monitor = MonitorDeDeriva(referencia, ventana=referencia.get("ventana", 280), umbral=referencia.get("umbral", 0.2))


class Metricas:
    """Metricas del sistema en memoria: latencia y codigo de cada /predecir."""

    def __init__(self):
        self.latencias_ms = []
        self.codigos = []

    def registrar(self, latencia_ms, codigo):
        self.latencias_ms.append(latencia_ms)
        self.codigos.append(codigo)

    def resumen(self):
        p50 = p95 = None
        if self.latencias_ms:
            p50 = round(float(np.percentile(self.latencias_ms, 50)), 2)
            p95 = round(float(np.percentile(self.latencias_ms, 95)), 2)
        return {
            "peticiones": len(self.codigos),
            "errores_validacion": sum(1 for codigo in self.codigos if codigo == 422),
            "errores_servidor": sum(1 for codigo in self.codigos if codigo >= 500),
            "latencia_p50_ms": p50,
            "latencia_p95_ms": p95,
        }


metricas = Metricas()
app = FastAPI(title="Alerta de alta demanda de emergencias ECU 911 (t+3)")


@app.middleware("http")
async def medir(request: Request, call_next):
    if request.url.path != "/predecir":
        return await call_next(request)
    inicio = time.perf_counter()
    try:
        respuesta = await call_next(request)
    except Exception:
        # Un error dentro de la ruta: se cuenta como error de servidor.
        respuesta = JSONResponse({"detail": "error interno del servicio"}, status_code=500)
    metricas.registrar((time.perf_counter() - inicio) * 1000, respuesta.status_code)
    return respuesta


Conteo = Annotated[float, Field(ge=0)]


class Consulta(BaseModel):
    """Lo que sabe quien pide la prediccion al cerrar el dia t."""
    cod_canton: str = Field(pattern=r"^\d{4}$", examples=["1701"])
    cod_provincia: str = Field(pattern=r"^\d{2}$", examples=["17"])
    fecha: date = Field(description="El dia t, que acaba de cerrar")
    es_feriado_t3: bool
    conteos: Annotated[list[Conteo], Field(min_length=DIAS_HISTORIA, max_length=DIAS_HISTORIA,
                                           description="Emergencias diarias del canton de t-28 a t; la ultima es la de t")]


@app.get("/salud")
def salud():
    return {"estado": "ok", "modelo_cargado": modelo is not None, "version_modelo": version_modelo}


@app.get("/metricas")
def ver_metricas():
    return metricas.resumen()


@app.get("/deriva")
def ver_deriva():
    if monitor is None:
        return {"estado": "sin referencia de deriva", "alerta": False}
    return monitor.estado()


@app.post("/predecir")
def predecir(consulta: Consulta):
    fila = features_de_historia(consulta.cod_canton, consulta.cod_provincia, consulta.fecha,
                                consulta.conteos, consulta.es_feriado_t3)
    probabilidad = round(float(modelo.predict_proba(fila)[0, 1]), 4)
    respuesta = {
        "id_prediccion": uuid.uuid4().hex,
        "cod_canton": consulta.cod_canton,
        "fecha_objetivo": (consulta.fecha + timedelta(days=3)).isoformat(),
        "probabilidad_alta_demanda": probabilidad,
        "alerta": probabilidad >= UMBRAL,
        "umbral": UMBRAL,
        "version_modelo": version_modelo,
    }
    registro = {
        "id_prediccion": respuesta["id_prediccion"],
        "momento": datetime.now().isoformat(),
        "version_modelo": version_modelo,
        **consulta.model_dump(mode="json"),
        "n_emergencias": consulta.conteos[-1],
        "fecha_objetivo": respuesta["fecha_objetivo"],
        "probabilidad_alta_demanda": probabilidad,
        "alerta": respuesta["alerta"],
    }
    Path(RUTA_REGISTRO).parent.mkdir(parents=True, exist_ok=True)
    with open(RUTA_REGISTRO, "a") as archivo:
        archivo.write(json.dumps(registro) + "\n")
    if monitor is not None:
        monitor.registrar({"n_emergencias": consulta.conteos[-1], "cod_provincia": consulta.cod_provincia})
    return respuesta
