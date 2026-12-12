"""Job de Spark del proyecto: demanda por canton y dia de la semana.

    cd laboratorios/semana-07-sesion-01/proyecto/procesamiento && python job_spark.py

Reescribe con la API de Spark la agregacion del mart de dbt
(marts_demanda_por_dia_semana), sobre el mismo archivo limpio, y la compara
contra pandas. Si los dos resultados no coinciden, termina con error.
"""

from pathlib import Path

import pandas as pd
from pyspark.sql import SparkSession
from pyspark.sql import functions as F

AQUI = Path(__file__).resolve().parent
LIMPIO = AQUI.parent / "data" / "processed" / "emergencias_limpias.csv"
SALIDA = AQUI / "resultado_demanda_por_dia"

# Con el esquema escrito, Spark no recorre el archivo una vez mas para
# inferirlo, y los codigos DPA conservan el cero inicial.
ESQUEMA = """
    cod_canton STRING, fecha DATE, canton STRING, cod_provincia STRING, provincia STRING,
    es_periodo_anomalo BOOLEAN, es_feriado_t3 BOOLEAN, n_emergencias INT, mes_origen STRING,
    es_sin_registro BOOLEAN, dia_semana INT, id_canton_dia STRING
"""

spark = SparkSession.builder.appName("ecu911-demanda-por-dia").master("local[*]").getOrCreate()
spark.sparkContext.setLogLevel("ERROR")

historico = spark.read.csv(str(LIMPIO), header=True, schema=ESQUEMA)
print(f"Particiones de lectura: {historico.rdd.getNumPartitions()}")
print(f"Filas leidas: {historico.count()}")

con_registro = historico.filter(~F.col("es_sin_registro"))
promedios = con_registro.groupBy("cod_canton").agg(F.avg("n_emergencias").alias("promedio_canton"))
resultado = (
    con_registro
    .join(promedios, "cod_canton")
    .withColumn("demanda_relativa", F.col("n_emergencias") / F.col("promedio_canton"))
    .groupBy("canton", "dia_semana")
    .agg(
        F.count("*").alias("dias"),
        F.sum("n_emergencias").alias("emergencias"),
        F.avg("n_emergencias").alias("promedio_diario"),
        F.avg("demanda_relativa").alias("demanda_relativa"),
    )
    .orderBy("canton", "dia_semana")
)
resultado.filter(F.col("canton") == "QUITO").show()
resultado.write.mode("overwrite").csv(str(SALIDA), header=True)

# La misma agregacion con pandas, que aqui cabe de sobra en memoria.
datos = pd.read_csv(LIMPIO)
datos = datos[~datos["es_sin_registro"]].copy()
datos["demanda_relativa"] = (datos["n_emergencias"]
                             / datos.groupby("cod_canton")["n_emergencias"].transform("mean"))
con_pandas = datos.groupby(["canton", "dia_semana"]).agg(
    dias=("n_emergencias", "size"),
    emergencias=("n_emergencias", "sum"),
    promedio_diario=("n_emergencias", "mean"),
    demanda_relativa=("demanda_relativa", "mean"),
)
con_spark = resultado.toPandas().set_index(["canton", "dia_semana"]).sort_index()
spark.stop()

diferencia = (con_spark.astype(float) - con_pandas.astype(float)).abs().to_numpy().max()
print(f"Grupos: {len(con_spark)} con Spark, {len(con_pandas)} con pandas")
print(f"Emergencias: {con_spark['emergencias'].sum()} con Spark, {int(con_pandas['emergencias'].sum())} con pandas")
print(f"Diferencia maxima en cualquier columna: {diferencia:.1e}")
if len(con_spark) != len(con_pandas) or not diferencia < 1e-6:
    raise SystemExit("Spark y pandas no coinciden.")
print("Spark y pandas coinciden.")
