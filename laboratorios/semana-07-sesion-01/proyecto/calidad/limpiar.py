"""Limpieza de las emergencias diarias, con lo decidido en
diagnostico_proyecto.ipynb.

    cd laboratorios/semana-07-sesion-01/proyecto/calidad && python limpiar.py

Lee data/raw/emergencias_diarias.csv (lo que acumulo la ingesta) y deja
data/processed/emergencias_limpias.csv, el archivo que leen el warehouse y el
job de Spark.
"""

from pathlib import Path

import pandas as pd

DATOS = Path(__file__).resolve().parents[1] / "data"
ENTRADA = DATOS / "raw" / "emergencias_diarias.csv"
SALIDA = DATOS / "processed" / "emergencias_limpias.csv"

CLAVE = ["cod_canton", "fecha"]
# Un canton con mediana de 30 o mas emergencias por dia que registra menos del
# 5% de esa mediana no tuvo un dia tranquilo: no registro. En los cantones mas
# chicos un 0 es un dia real.
MEDIANA_MINIMA = 30
PROPORCION_MINIMA = 0.05


def leer(ruta=ENTRADA):
    # Los codigos DPA son texto: como numero, 0101 (Cuenca) queda en 101.
    return pd.read_csv(ruta, dtype={"cod_canton": str, "cod_provincia": str})


def limpiar(datos):
    datos = datos.drop_duplicates().copy()
    datos["fecha"] = pd.to_datetime(datos["fecha"], format="%Y-%m-%d")
    datos["n_emergencias"] = pd.to_numeric(datos["n_emergencias"], errors="coerce")

    repetidas = datos.duplicated(CLAVE).sum()
    if repetidas:
        raise ValueError(f"{repetidas} canton-dia con mas de un conteo: hay que decidir cual vale antes de seguir")

    # Los dias sin registro quedan como faltantes y marcados, no como 0 ni
    # rellenados con un promedio.
    mediana = datos.groupby("cod_canton")["n_emergencias"].transform("median")
    datos["es_sin_registro"] = (mediana >= MEDIANA_MINIMA) & (datos["n_emergencias"] < PROPORCION_MINIMA * mediana)
    datos["n_emergencias"] = datos["n_emergencias"].mask(datos["es_sin_registro"]).astype("Int64")

    datos["dia_semana"] = datos["fecha"].dt.dayofweek + 1
    datos["id_canton_dia"] = datos["cod_canton"] + "-" + datos["fecha"].dt.strftime("%Y%m%d")
    return datos.sort_values(CLAVE).reset_index(drop=True)


if __name__ == "__main__":
    crudo = leer()
    limpio = limpiar(crudo)
    SALIDA.parent.mkdir(parents=True, exist_ok=True)
    limpio.to_csv(SALIDA, index=False)
    print(f"Filas leidas: {len(crudo)} | duplicadas quitadas: {len(crudo) - len(limpio)}")
    print(f"Dias sin registro, ahora faltantes: {limpio['es_sin_registro'].sum()}")
    print(limpio[limpio["es_sin_registro"]].groupby("canton")["fecha"].agg(["count", "min", "max"]))
    print(f"Guardado {SALIDA.name} con {len(limpio)} filas.")
