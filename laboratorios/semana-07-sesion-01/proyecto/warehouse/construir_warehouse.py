"""Carga el archivo limpio del proyecto a un warehouse local de DuckDB.

    cd laboratorios/semana-07-sesion-01/proyecto/warehouse && python construir_warehouse.py

Lee el archivo de data/processed/ (el que deja calidad/limpiar.py), nunca el
crudo de data/raw/. La tabla se vuelve a crear en cada corrida.
"""

from pathlib import Path

import duckdb
import pandas as pd

AQUI = Path(__file__).resolve().parent
LIMPIO = AQUI.parent / "data" / "processed" / "emergencias_limpias.csv"

con = duckdb.connect(str(AQUI / "ecu911.duckdb"))

# Los codigos DPA se declaran como texto: read_csv_auto los leeria como
# numero y perderia el cero inicial.
con.execute(f"""
    CREATE OR REPLACE TABLE raw_emergencias AS
    SELECT * FROM read_csv_auto('{LIMPIO}', types={{'cod_canton': 'VARCHAR', 'cod_provincia': 'VARCHAR'}})
""")

total_filas = con.execute("SELECT COUNT(*) FROM raw_emergencias").fetchone()[0]
filas_archivo = len(pd.read_csv(LIMPIO))
print(f"Filas cargadas: {total_filas} | filas del archivo limpio: {filas_archivo}")
if total_filas != filas_archivo:
    raise SystemExit("La cuenta del warehouse no coincide con la del archivo limpio.")

# Que cantones concentran la demanda, y cuanto varia cada uno entre su dia mas
# tranquilo y el mas cargado?
print(con.execute("""
    SELECT canton,
           SUM(n_emergencias) AS emergencias,
           ROUND(AVG(n_emergencias), 1) AS promedio_diario,
           MIN(n_emergencias) AS minimo,
           MAX(n_emergencias) AS maximo,
           ROUND(100.0 * SUM(n_emergencias) / SUM(SUM(n_emergencias)) OVER (), 1) AS porcentaje
    FROM raw_emergencias
    GROUP BY canton
    ORDER BY emergencias DESC
""").df().to_string(index=False))

con.close()
