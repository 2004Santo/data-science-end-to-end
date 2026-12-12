"""Ingesta del proyecto: emergencias diarias del ECU 911 por canton.

La fuente es la muestra de la OBT del PSet 2 (10 cantones, una fila por canton
y dia). Se carga a Postgres un mes a la vez, como publica el portal de datos
abiertos: cada ejecucion borra el mes y lo vuelve a insertar en la misma
transaccion, asi que repetir un mes no duplica filas.

    python ingesta.py --mes 2026-08                  un mes
    python ingesta.py --fecha 2026-09-10             el mes anterior a esa fecha
    python ingesta.py --mes 2026-07 2026-08          varios meses
    python ingesta.py --exportar ../data/raw/emergencias_diarias.csv

La conexion sale de las variables PG_HOST, PG_PORT, PG_DATABASE, PG_USER y
PG_PASSWORD. La ruta de la fuente, de --fuente o de la variable FUENTE.
"""

import argparse
import os
import sys
import time

import pandas as pd
from sqlalchemy import create_engine, text
from sqlalchemy.engine import URL
from sqlalchemy.exc import OperationalError

TABLA = "emergencias_diarias"
# Solo lo que trae la fuente. Los rezagos, las medias moviles y el conteo de
# t+3 que tambien estan en la OBT se calculan despues, en el modelado.
COLUMNAS = ["cod_canton", "fecha", "canton", "cod_provincia", "provincia",
            "es_periodo_anomalo", "es_feriado_t3", "n_emergencias"]


def conectar(intentos=10, espera_segundos=3):
    """Reintenta hasta que Postgres acepta conexiones: depends_on solo espera
    a que el contenedor arranque."""
    url = URL.create(
        "postgresql",
        username=os.environ["PG_USER"],
        password=os.environ["PG_PASSWORD"],
        host=os.environ["PG_HOST"],
        port=int(os.environ.get("PG_PORT", "5432")),
        database=os.environ["PG_DATABASE"],
    )
    motor = create_engine(url)
    for intento in range(1, intentos + 1):
        try:
            with motor.connect():
                print(f"Conexion a Postgres lista (intento {intento}).")
                return motor
        except OperationalError:
            print(f"Postgres no acepta conexiones (intento {intento}/{intentos}), espero {espera_segundos}s.")
            time.sleep(espera_segundos)
    sys.exit("Postgres no acepto conexiones: termino con error para que el orquestador reintente.")


def leer_fuente(ruta):
    # Los codigos DPA se leen como texto para no perder el cero inicial
    # (0101 es Cuenca; como numero quedaria 101).
    return pd.read_csv(ruta, usecols=COLUMNAS, parse_dates=["fecha"],
                       dtype={"cod_canton": str, "cod_provincia": str})[COLUMNAS]


def crear_tabla(motor):
    with motor.begin() as con:
        con.execute(text(f"""
            CREATE TABLE IF NOT EXISTS {TABLA} (
                cod_canton          TEXT,
                fecha               DATE,
                canton              TEXT,
                cod_provincia       TEXT,
                provincia           TEXT,
                es_periodo_anomalo  BOOLEAN,
                es_feriado_t3       BOOLEAN,
                n_emergencias       INTEGER,
                mes_origen          TEXT,
                cargado_en          TIMESTAMPTZ DEFAULT now()
            )"""))


def cargar_mes(motor, fuente, mes):
    filas = fuente[fuente["fecha"].dt.strftime("%Y-%m") == mes].copy()
    if filas.empty:
        sys.exit(f"{mes}: la fuente todavia no tiene ese mes.")
    filas["fecha"] = filas["fecha"].dt.date
    filas["mes_origen"] = mes
    with motor.begin() as con:
        con.execute(text(f"DELETE FROM {TABLA} WHERE mes_origen = :mes"), {"mes": mes})
        filas.to_sql(TABLA, con, if_exists="append", index=False, method="multi", chunksize=1000)
    print(f"{mes}: {len(filas)} filas cargadas en {TABLA}.")
    return len(filas)


def exportar(motor, destino):
    consulta = f"SELECT {', '.join(COLUMNAS)}, mes_origen FROM {TABLA} ORDER BY cod_canton, fecha"
    datos = pd.read_sql(text(consulta), motor)
    datos.to_csv(destino, index=False)
    print(f"{len(datos)} filas, {datos['mes_origen'].nunique()} meses, exportadas a {destino}.")


def main():
    opciones = argparse.ArgumentParser(description="Ingesta mensual de emergencias del ECU 911.")
    opciones.add_argument("--mes", nargs="*", default=[], help="uno o varios meses, AAAA-MM")
    opciones.add_argument("--fecha", default="", help="carga el mes anterior a esta fecha")
    opciones.add_argument("--fuente", default=os.environ.get("FUENTE", "/fuente/obt_emergencias_muestra.csv"))
    opciones.add_argument("--exportar", default="", metavar="CSV", help="escribe el historico acumulado en un CSV")
    args = opciones.parse_args()
    # Kestra pasa --mes "" cuando la ejecucion no indica un mes.
    args.mes = [mes for mes in args.mes if mes]
    if not (args.mes or args.fecha or args.exportar):
        opciones.error("indica --mes, --fecha o --exportar")

    motor = conectar()
    crear_tabla(motor)

    if args.exportar:
        exportar(motor, args.exportar)
        return

    fuente = leer_fuente(args.fuente)
    if args.mes:
        meses = args.mes
    else:
        # El portal publica cada mes cuando ya termino: la ejecucion del 10 de
        # septiembre trae agosto.
        meses = [str(pd.Period(args.fecha[:7], freq="M") - 1)]

    total = sum(cargar_mes(motor, fuente, mes) for mes in meses)
    print(f"Ingesta completa: {total} filas, {len(meses)} mes(es).")


if __name__ == "__main__":
    main()
