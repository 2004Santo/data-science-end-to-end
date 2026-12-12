# Semana 6, Sesión 1: Procesamiento por lotes de datos históricos

> Objetivo de la sesión: procesar los datos históricos de tu proyecto, que no caben en memoria, mediante un job de procesamiento distribuido por lotes.

**Lectura previa de esta sesión:** ["Batch and Streaming in the World of Data Science and Data Engineering"](https://medium.com/capital-one-tech/batch-and-streaming-in-the-world-of-data-science-and-data-engineering-2cc029cdf554), Capital One Tech.

**Referencia de esta sesión:** [Data Engineering Zoomcamp, módulo de batch processing (DataTalksClub)](https://github.com/DataTalksClub/data-engineering-zoomcamp/tree/main/06-batch). Este laboratorio usa Spark en modo local (`local[*]`), sobre los núcleos de tu propia máquina (tu Codespace o tu laptop), sin ningún clúster real: el mismo criterio que ya usó este curso con Docker/Terraform locales (Semana 3), Kestra local (Semana 4) y DuckDB local (Semana 5).

## Requisitos antes de esta sesión

1. **Java 17 y PySpark 3.5.3.** En el Codespace ya vienen instalados. En tu laptop, instala OpenJDK 17 (en Mac, con Homebrew: `brew install openjdk@17`) y después corre `pip install -r requirements.txt` desde la raíz del repositorio, que fija PySpark en la versión 3.5.3 (compatible con Java 8/11/17; la rama 4.x de PySpark exige Java 17 o superior). Verifica con:
   ```
   java -version
   python3 -c "import pyspark; print(pyspark.__version__)"
   ```
2. Ten a mano el archivo histórico real que tu pipeline orquestado de la Semana 4 genera para tu proyecto, y al menos una transformación de pandas que ya escribiste sobre ese archivo en una sesión anterior (Semana 4, Sesión 2, o Semana 5).

**Si ves un error de red al arrancar Spark (`UnknownHostException`) que no te deja ver la salida del programa:** corre el script con la variable de ambiente `SPARK_LOCAL_IP=127.0.0.1` antes del comando, por ejemplo `SPARK_LOCAL_IP=127.0.0.1 python3 mi_job.py`. No es un error de tu código. En el Codespace esta variable ya viene configurada, así que ahí no deberías verlo.

## Antes de empezar

A partir de la lectura previa:

**Según el artículo, ¿qué distingue a un job de procesamiento por lotes (batch) de un job de procesamiento en tiempo real (streaming)?**

El batch procesa un conjunto de datos ya acumulado, con principio y fin, cada cierto tiempo, y termina. El streaming procesa cada evento a medida que llega, sobre un flujo que no termina, y por eso está siempre corriendo. Se elige según cuánto puede esperar la decisión.

**El artículo describe el procesamiento distribuido como una forma de repartir el trabajo entre varias máquinas o núcleos. ¿Qué problema resuelve repartir el trabajo, que un solo proceso de pandas no resuelve?**

El límite de una sola máquina. Pandas carga todo en la memoria de un proceso y trabaja, en general, con un núcleo. Al repartir en particiones, cada núcleo o máquina procesa una parte que sí cabe, y después se combinan los resultados. Se puede crecer agregando máquinas.

## Pregunta de apertura

Tu pipeline de la Semana 4 lleva semanas acumulando el histórico de tu proyecto. Un día ese archivo pesa más que la memoria RAM de tu laptop. ¿Qué le pasa exactamente a un script de pandas que intenta leerlo con `pd.read_csv()`, y por qué?

Intenta cargar el archivo entero en RAM. Al no caber, el sistema empieza a usar el disco como memoria y todo se vuelve muy lento, hasta que Python lanza `MemoryError` o el sistema mata el proceso. Suele pasar antes de lo esperado, porque un CSV en pandas puede ocupar varias veces su tamaño en disco, sobre todo con columnas de texto.

## Ejercicio 1: ventas por categoría, con Spark

Archivo: [`starter/ejercicio1_spark.py`](./starter/ejercicio1_spark.py), sobre [`starter/ventas.csv`](./starter/ventas.csv): la misma pregunta de la Semana 5 (monto total por categoría), ahora con la API de DataFrames de Spark. El script ya arranca Spark, lee el archivo e imprime cada paso; faltan 4 `TODO`. Córrelo una vez antes de tocar nada:

```
cd laboratorios/semana-06-sesion-01/starter
python3 ejercicio1_spark.py
```

**Respuesta 1 (TODO 1), antes de ver la solución:** con el filtro escrito, `spark.read.csv(...)` y `.filter(...)` todavía no ejecutan nada. ¿En qué línea del script se lee de verdad el archivo?

En `electronica.count()`, dentro del `print`, que es la primera acción después del filtro. `filter` solo agrega un paso al plan. Hay una excepción: con `inferSchema=True`, `spark.read.csv` sí recorre el archivo una vez para adivinar los tipos.

**Respuesta 2 (TODO 2 y 3):** ¿qué método de la API de Spark esperas que sea el equivalente del `GROUP BY` de SQL que usaste con DuckDB? ¿Cuántas filas tendrá `resumen`?

`.groupBy("categoria").agg(...)`. `resumen` tiene 3 filas: electrónica, hogar y ropa.

**Respuesta 3 (TODO 4):** cuando `resumen.write.csv(...)` corre, ¿esperas un solo archivo `.csv`, como `df.to_csv()` de pandas, o algo distinto?

Algo distinto: una carpeta. Cada partición escribe su propio archivo `part-...csv`, y al final aparece `_SUCCESS` para indicar que terminó completo.

**Lo que confirmó la salida, TODO por TODO:**

- TODO 1: de 12 ventas, 3 son de electrónica.
- TODO 2: aparece la columna `monto` (la venta 1: 1 × 7.38 = 7.38).
- TODO 3: electrónica 676.5 (3 ventas), hogar 215.23 (5) y ropa 214.92 (4).
- TODO 4: en `resumen_por_categoria/` hay un solo `part-00000-...csv`, `_SUCCESS` vacío y dos archivos ocultos `.crc` de verificación. Es uno solo porque el archivo es pequeño y cabe en una partición.

## Durante el ConcepTest

**Tu voto, antes de discutir en pareja** (A, B, C o D):

Sin letra: las opciones se proyectaron en clase y no están en este README. En palabras: Spark es perezoso. Las transformaciones (`filter`, `withColumn`, `groupBy`) solo arman un plan; las acciones (`count`, `show`, `write`) lo ejecutan.

**Tu razonamiento:**

Al conocer todo el plan antes de empezar, Spark puede leer solo lo necesario y juntar pasos. La consecuencia práctica es que un error en una transformación puede aparecer líneas más abajo, en la primera acción, y que dos acciones sobre el mismo resultado lo calculan dos veces si no se guarda con `cache()`.

**Después de discutir en pareja, ¿cambiaste de voto? ¿Por qué?**

No tengo anotada una discusión en pareja. Cambiaría de posición si el filtro por sí solo mostrara trabajo en Spark, y no lo hace hasta el `count()`.

## Ejercicio 2: costo de envíos por ciudad

Solo o en pareja. Archivo: [`starter/ejercicio2_envios.py`](./starter/ejercicio2_envios.py), sobre [`starter/envios.csv`](./starter/envios.csv). Son los mismos pasos del Ejercicio 1 sobre otro archivo, más uno nuevo (TODO 5): calcular el mismo total con pandas para confirmar el resultado de Spark. Al final, el script imprime una comprobación por TODO: completa los 5 hasta que todas digan `OK`.

```
python3 ejercicio2_envios.py
```

**Respuesta 1:** ¿qué ciudad tiene el costo total más alto, y cuántos envíos quedaron fuera por no estar entregados?

Guayaquil, con 48.0 (4 envíos). Siguen Cuenca con 26.0 y Quito con 22.75. Quedaron fuera 4 de 14 envíos: 2 devueltos y 2 en ruta.

**Respuesta 2:** en el TODO 5, pandas leyó el archivo completo en memoria. ¿Por qué tiene sentido verificar contra pandas en este archivo, y por qué no lo harías con el histórico de la pregunta de apertura, el que ya no cabe en la RAM de tu laptop?

Porque son 14 filas: pandas las lee al instante, y es una segunda forma de hacer el cálculo que confirma que escribí bien el job (96.75 en los dos). Con el histórico que no cabe en la RAM, pandas fallaría por la misma razón por la que uso Spark. Ahí se verifica sobre una muestra, o comparando totales calculados por el warehouse.

**Si terminas antes:** en el Ejercicio 1, `monto_total` de hogar salió `215.23000000000002`. ¿Es un error de Spark? ¿Lo verías también con pandas?

No es un error de Spark. Los decimales se guardan en binario y números como 9.99 o 18.75 × 2 sumados con otros no tienen una representación exacta; el resto aparece al final. Pandas usa el mismo formato (`float64`) y puede mostrar el mismo resto o uno parecido, según el orden de la suma. Para dinero se usa un tipo decimal o se redondea al mostrar.

## Ejercicio 3: reescribe una transformación de tu proyecto como job de Spark

Elige una transformación de pandas que ya escribiste sobre el archivo histórico de tu propio proyecto (una columna calculada, una agregación por categoría), y reescríbela con la API de DataFrames de Spark. Parte de la plantilla [`plantilla-spark/construir_job_spark.py`](./plantilla-spark/construir_job_spark.py), que trae los `TODO` marcados en vez del script en blanco: cópiala a `psets/proyecto/procesamiento/job_spark.py` y complétala ahí.

### Paso 1: lee tu archivo con Spark (5 minutos)

Reemplaza la ruta del archivo histórico real de tu proyecto.

`data/processed/emergencias_limpias.csv`, el mismo archivo limpio que carga el warehouse. Spark leyó 1840 filas en una partición. El job es [`semana-07-sesion-01/proyecto/procesamiento/job_spark.py`](../semana-07-sesion-01/proyecto/procesamiento/job_spark.py). Escribí el esquema en vez de inferirlo, para conservar el cero inicial de los códigos de cantón.

### Paso 2: reescribe tu transformación (10 minutos)

Con `withColumn()` para la columna calculada y `groupBy().agg()` para la agregación, reproduce exactamente el mismo cálculo que ya hacías con pandas.

La del mart de dbt: quitar los días sin registro, dividir cada día para el promedio de su cantón (`withColumn`) y agrupar por cantón y día de la semana (`groupBy().agg()`). Responde qué días se concentra la demanda en cada cantón. En Quito, el sábado promedia 2452 emergencias (22% sobre lo normal) y el lunes 1685 (16% debajo).

### Paso 3: corre el job y compara contra pandas (5 minutos)

Confirma que el resultado de Spark coincide con el resultado que ya conocías de pandas.

70 grupos y 842 933 emergencias con Spark y con pandas, los mismos que da el mart de dbt. La diferencia máxima en cualquier columna es 4.4e-16, puro redondeo. El job termina con error si los resultados no coinciden.

## Antes de la próxima sesión

Ya reescribiste una transformación de tu proyecto para que corra en particiones, sobre un histórico ya acumulado.

Pregunta: hoy procesaste un histórico ya acumulado, de una sola vez. ¿Qué pasa si tu proyecto necesita reaccionar a cada dato nuevo apenas llega, sin esperar a que se acumule un lote?

El batch no alcanza: el dato nuevo espera hasta la siguiente corrida. Haría falta un sistema de eventos, donde cada dato se publica al ocurrir y un consumidor que siempre está corriendo reacciona. Antes hay que preguntarse si la decisión de verdad pierde valor por esperar.
