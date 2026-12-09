"""Pruebas del servicio. Desde la raiz del fork:

    pytest psets/proyecto -v

No usan servicio/modelo.joblib (no existe en GitHub Actions) ni el registro de
MLflow: reemplazan el modelo por uno de prueba que responde siempre la misma
probabilidad, con una version inventada, y el registro de predicciones por un
archivo temporal. Revisan el contrato del servicio, no la calidad del modelo.
"""

import json

import numpy as np
import pandas as pd
import pytest
from fastapi.testclient import TestClient
from sklearn.dummy import DummyClassifier
from sklearn.pipeline import Pipeline

from modelado.pipeline_proyecto import DIAS_HISTORIA, construir_preparacion, features_de_historia
from servicio import api
from servicio.deriva import MonitorDeDeriva

CONSULTA = {
    "cod_canton": "1701",
    "cod_provincia": "17",
    "fecha": "2026-01-15",
    "es_feriado_t3": False,
    "conteos": [1800 + dia for dia in range(DIAS_HISTORIA)],
}

REFERENCIA = {
    "n_emergencias": {"cortes": [100.0], "proporciones": [0.5, 0.5]},
    "cod_provincia": {"categorias": ["17", "09"], "proporciones": [0.5, 0.5]},
}


def modelo_de_prueba():
    """La preparacion real con un modelo que responde 0.25 a todo: un pico de cuatro."""
    filas = pd.concat([features_de_historia("1701", "17", "2026-01-15", CONSULTA["conteos"], False)] * 4)
    modelo = Pipeline([("preparar", construir_preparacion()), ("modelo", DummyClassifier(strategy="prior"))])
    modelo.fit(filas, [1, 0, 0, 0])
    return modelo


class ModeloRoto:
    def predict_proba(self, filas):
        raise RuntimeError("el modelo fallo")


@pytest.fixture
def cliente(tmp_path, monkeypatch):
    monkeypatch.setattr(api, "modelo", modelo_de_prueba())
    monkeypatch.setattr(api, "version_modelo", "7")
    monkeypatch.setattr(api, "RUTA_REGISTRO", str(tmp_path / "predicciones.jsonl"))
    monkeypatch.setattr(api, "metricas", api.Metricas())
    monkeypatch.setattr(api, "monitor", MonitorDeDeriva(REFERENCIA, ventana=4, umbral=0.2))
    return TestClient(api.app, raise_server_exceptions=False)


def test_salud(cliente):
    respuesta = cliente.get("/salud")
    assert respuesta.status_code == 200
    assert respuesta.json() == {"estado": "ok", "modelo_cargado": True, "version_modelo": "7"}


def test_prediccion_valida(cliente):
    respuesta = cliente.post("/predecir", json=CONSULTA)
    assert respuesta.status_code == 200
    cuerpo = respuesta.json()
    assert cuerpo["probabilidad_alta_demanda"] == 0.25
    assert cuerpo["alerta"] is True                 # 0.25 alcanza el umbral de 0.1
    assert cuerpo["fecha_objetivo"] == "2026-01-18"  # t + 3
    assert cuerpo["cod_canton"] == "1701"


def test_prediccion_incluye_la_version(cliente):
    respuesta = cliente.post("/predecir", json=CONSULTA)
    assert respuesta.json()["version_modelo"] == "7"


@pytest.mark.parametrize("cambio", [
    {"conteos": [10] * 5},                  # historia incompleta
    {"conteos": [-1] * DIAS_HISTORIA},     # conteos negativos
    {"cod_canton": "QUITO"},                # codigo que no es DPA
    {"fecha": "ayer"},
])
def test_entrada_invalida_recibe_422(cliente, cambio):
    respuesta = cliente.post("/predecir", json={**CONSULTA, **cambio})
    assert respuesta.status_code == 422


def test_falta_un_campo_recibe_422(cliente):
    consulta = {clave: valor for clave, valor in CONSULTA.items() if clave != "es_feriado_t3"}
    assert cliente.post("/predecir", json=consulta).status_code == 422


def test_cada_prediccion_queda_registrada(cliente):
    respuesta = cliente.post("/predecir", json=CONSULTA).json()
    with open(api.RUTA_REGISTRO) as archivo:
        lineas = [json.loads(linea) for linea in archivo]
    assert len(lineas) == 1
    registro = lineas[0]
    assert registro["id_prediccion"] == respuesta["id_prediccion"]
    assert registro["version_modelo"] == "7"
    # Lo que hace falta para unirla con la verdad: canton, fecha objetivo y la salida.
    assert registro["cod_canton"] == "1701"
    assert registro["fecha_objetivo"] == "2026-01-18"
    assert registro["probabilidad_alta_demanda"] == 0.25
    assert registro["conteos"] == CONSULTA["conteos"]


def test_metricas_separan_validacion_y_servidor(cliente, monkeypatch):
    cliente.post("/predecir", json=CONSULTA)                              # 200
    cliente.post("/predecir", json={**CONSULTA, "conteos": [1, 2]})       # 422
    monkeypatch.setattr(api, "modelo", ModeloRoto())
    assert cliente.post("/predecir", json=CONSULTA).status_code == 500   # 500
    resumen = cliente.get("/metricas").json()
    assert resumen["peticiones"] == 3
    assert resumen["errores_validacion"] == 1
    assert resumen["errores_servidor"] == 1
    assert resumen["latencia_p50_ms"] is not None and resumen["latencia_p95_ms"] is not None


def test_deriva_sin_alerta_con_ventana_parecida(cliente):
    for conteo, provincia in [(50, "17"), (500, "09"), (60, "17"), (400, "09")]:
        cliente.post("/predecir", json={**CONSULTA, "cod_provincia": provincia,
                                        "conteos": [conteo] * DIAS_HISTORIA})
    estado = cliente.get("/deriva").json()
    assert estado["predicciones_en_ventana"] == 4
    assert estado["alerta"] is False


def test_deriva_se_enciende_con_ventana_alejada(cliente):
    # Todas las consultas grandes y de una sola provincia: lejos de 50/50.
    for _ in range(4):
        cliente.post("/predecir", json={**CONSULTA, "conteos": [5000] * DIAS_HISTORIA})
    estado = cliente.get("/deriva").json()
    assert estado["alerta"] is True
    assert estado["psi"]["n_emergencias"] > 0.2


def test_psi_igual_es_cero():
    from servicio.deriva import psi
    assert psi([0.5, 0.5], [0.5, 0.5]) == 0.0
    assert np.isclose(psi([0.5, 0.5], [0.9, 0.1]), 0.8789, atol=1e-3)
