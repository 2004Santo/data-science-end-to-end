"""El desempeno del modelo en produccion: une cada prediccion del registro
del servicio (monitoreo/predicciones.jsonl) con la verdad, y calcula la
metrica de la Semana 11 por mes y por version.

La verdad es si el dia t+3 supero el P90 del canton (el mismo de
entrenamiento). El conteo de t+3 lo publica el ECU 911 en datos abiertos una
vez al mes: un mes se puede juzgar cuando ya se publico el archivo del mes
de sus fechas objetivo. Con --hoy AAAA-MM-DD se juzgan solo esos meses (se
supone que el archivo de un mes sale DEMORA_PUBLICACION dias despues de que
termina). Mientras tanto, las metricas tempranas (tasa de alertas y
probabilidad media) se calculan el mismo dia.

Desde psets/proyecto/:

    python -m monitoreo.desempeno
    python -m monitoreo.desempeno --hoy 2026-03-10
"""

import argparse
from pathlib import Path

import pandas as pd
from sklearn.metrics import average_precision_score

from modelado.pipeline_proyecto import OBJETIVO, cargar_datos, costo_por_100

CARPETA = Path(__file__).resolve().parent
DEMORA_PUBLICACION = 30          # dias despues de fin de mes en que se publica el archivo del mes
AP_REFERENCIA = 0.1408           # AP en la prueba temporal con que se aprobo la version 1
COSTO_REFERENCIA = 56.70         # costo por 100 canton-dias en esa prueba (63.68 sin modelo)
TASA_ALERTAS_REFERENCIA = 0.1274  # fraccion de canton-dias con alerta en esa prueba


def leer_registro(ruta=CARPETA / "predicciones.jsonl"):
    registro = pd.read_json(ruta, lines=True, dtype={"cod_canton": str, "version_modelo": str})
    registro["fecha"] = pd.to_datetime(registro["fecha"])
    registro["fecha_objetivo"] = pd.to_datetime(registro["fecha_objetivo"])
    registro["mes"] = registro["fecha_objetivo"].dt.to_period("M").astype(str)
    return registro


def unir_con_verdad(registro, verdad):
    """Una fila por prediccion con y_3 (la verdad de t+3), si ya se conoce."""
    verdad = verdad[["cod_canton", "fecha", OBJETIVO]]
    return registro.merge(verdad, on=["cod_canton", "fecha"], how="left")


def maduros(unidos, hoy):
    """Solo las predicciones cuyo mes objetivo ya se publico al dia hoy."""
    fin_de_mes = unidos["fecha_objetivo"].dt.to_period("M").dt.end_time.dt.normalize()
    return unidos[fin_de_mes + pd.Timedelta(days=DEMORA_PUBLICACION) <= pd.Timestamp(hoy)]


def metricas_tempranas(registro):
    """Lo que se sabe el mismo dia, por mes y version: cuantas alertas y que
    probabilidad media. No dice si el modelo acierta, solo si se comporta
    distinto."""
    return registro.groupby(["mes", "version_modelo"]).agg(
        predicciones=("id_prediccion", "size"),
        tasa_alertas=("alerta", "mean"),
        probabilidad_media=("probabilidad_alta_demanda", "mean"),
    ).round(4)


def desempeno(unidos):
    """Por mes y version: picos reales, alertas, recall, precision, AP y
    costo por 100 canton-dias, con y sin modelo."""
    filas = []
    for (mes, version), grupo in unidos.dropna(subset=[OBJETIVO]).groupby(["mes", "version_modelo"]):
        y = grupo[OBJETIVO].astype(int)
        alertas = grupo["alerta"].astype(bool)
        aciertos = int((alertas & (y == 1)).sum())
        filas.append({
            "mes": mes, "version_modelo": version, "predicciones": len(grupo),
            "picos": int(y.sum()), "alertas": int(alertas.sum()),
            "recall": round(aciertos / y.sum(), 3) if y.sum() else None,
            "precision": round(aciertos / alertas.sum(), 3) if alertas.sum() else None,
            "ap": round(average_precision_score(y, grupo["probabilidad_alta_demanda"]), 4) if y.sum() else None,
            "costo_por_100": costo_por_100(y, alertas),
            "costo_sin_modelo": costo_por_100(y, [False] * len(y)),
        })
    tabla = pd.DataFrame(filas)
    if not tabla.empty:
        tabla["ahorro_por_100"] = (tabla["costo_sin_modelo"] - tabla["costo_por_100"]).round(2)
    return tabla


if __name__ == "__main__":
    argumentos = argparse.ArgumentParser()
    argumentos.add_argument("--hoy", default=None, help="fecha del reporte (AAAA-MM-DD); por defecto, sin demora")
    hoy = argumentos.parse_args().hoy

    registro = leer_registro()
    unidos = unir_con_verdad(registro, cargar_datos())
    if hoy:
        unidos = maduros(unidos, hoy)
    print(f"{len(registro)} predicciones en el registro; {unidos[OBJETIVO].notna().sum()} ya tienen su verdad"
          + (f" al {hoy}" if hoy else ""))
    print("\nMetricas tempranas (el mismo dia):")
    print(metricas_tempranas(registro).to_string())
    tabla = desempeno(unidos)
    tabla.to_csv(CARPETA / "desempeno_mensual.csv", index=False)
    print("\nDesempeno por mes de la fecha objetivo (cuando llega la verdad):")
    print(tabla.to_string(index=False))
    total = unidos.dropna(subset=[OBJETIVO])
    if len(total):
        print(f"\nTotal: costo por 100 {costo_por_100(total[OBJETIVO], total['alerta'])} con el modelo, "
              f"{costo_por_100(total[OBJETIVO], [False] * len(total))} sin modelo "
              f"(referencia de aprobacion {COSTO_REFERENCIA})")
