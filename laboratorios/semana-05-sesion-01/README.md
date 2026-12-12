# Semana 5, Sesión 1: Data warehouse y data lake

> Objetivo de la sesión: elegir entre un data warehouse y un data lake para los datos de tu proyecto, justificando la decisión según el tipo de dato y el patrón de consulta.

**Lectura previa de esta sesión:** ["Data Lakes vs Data Warehouses Explained"](https://www.databricks.com/blog/data-lakes-vs-data-warehouses-what-your-organization-needs-know), Databricks.

**Referencia de esta sesión:** [BigQuery, documentación oficial](https://cloud.google.com/bigquery/docs/introduction). Este laboratorio usa DuckDB como warehouse local: cumple el mismo rol conceptual que BigQuery (base de datos analítica que recibe datos estructurados y sirve consultas SQL agregadas) sin necesitar ninguna cuenta de nube ni facturación, el mismo criterio que ya usó este curso con Docker/Terraform locales (Semana 3) y con Kestra local (Semana 4).

## Requisitos antes de esta sesión

1. **Python con `pandas` ya instalado**, el mismo de sesiones pasadas.
2. **DuckDB:** ya viene en el Codespace. En tu laptop, instálalo con `pip install -r requirements.txt` desde la raíz del repositorio, que fija la misma versión del Codespace. Verifica con:
   ```
   python -c "import duckdb; print(duckdb.__version__)"
   ```
3. Ten a mano el archivo (o los archivos) que tu pipeline orquestado de la Semana 4, Sesión 1 genera para tu proyecto. Si todavía no lo has corrido desde entonces, corre tu flow de Kestra al menos una vez antes de esta sesión.

## Antes de empezar

A partir de la lectura previa:

**Según el artículo, ¿qué tipo de dato y qué patrón de consulta hacen que un equipo prefiera un data warehouse en vez de un data lake?**

Datos estructurados, ya limpios y con un esquema definido antes de cargarlos (schema-on-write), y consultas SQL repetidas: reportes, dashboards y métricas de negocio que tienen que responder rápido y dar siempre el mismo número.

**¿Y qué tipo de dato y qué patrón de consulta hacen que un equipo prefiera un data lake?**

Datos crudos de cualquier tipo, incluidos los no estructurados (imágenes, logs, audio), guardados en su formato original y sin esquema hasta que se leen (schema-on-read). El patrón es exploratorio: ciencia de datos y machine learning, cuando todavía no se sabe qué se va a preguntar. El almacenamiento es más barato y el rendimiento, más variable.

## Pregunta de apertura

Un equipo de finanzas necesita generar el mismo reporte de ventas todos los lunes, con columnas fijas (fecha, producto, monto), para cargarlo directo a un dashboard. Un equipo de machine learning recolecta clics, logs de la aplicación e imágenes de producto, en formatos distintos, sin saber todavía qué de todo eso va a usar en un modelo futuro. ¿Cuál de los dos necesita un data warehouse, y cuál un data lake?

Finanzas necesita un warehouse: columnas fijas, la misma consulta cada lunes y un dashboard que la lee directo. Machine learning necesita un data lake: formatos distintos y preguntas que todavía no existen. Forzar esas imágenes y logs a un esquema hoy obligaría a decidir qué se bota antes de saber qué sirve.

## Ejercicio 1: un warehouse local con pedidos y clientes

Archivo: [`starter/ejercicio1_warehouse.py`](./starter/ejercicio1_warehouse.py), sobre [`starter/pedidos.csv`](./starter/pedidos.csv) (pedidos de una tienda: categoría, cantidad, precio unitario) y [`starter/clientes.csv`](./starter/clientes.csv) (ciudad y segmento de cada cliente). El script ya se conecta al warehouse, imprime cada paso y cierra la conexión; faltan 4 `TODO`. Córrelo una vez antes de tocar nada:

```
cd laboratorios/semana-05-sesion-01/starter
python3 ejercicio1_warehouse.py
```

**Respuesta 1 (TODO 1), antes de ver la solución:** sin el TODO 1, `SHOW TABLES` sale vacío y aun así el Paso 3 devuelve filas. ¿De dónde las está leyendo? ¿Qué cambia cuando `pedidos` es una tabla del warehouse?

Del CSV: `ORIGEN_PEDIDOS` vale `read_csv_auto('pedidos.csv')` y DuckDB vuelve a leer el archivo en cada consulta. Con la tabla, los datos quedan guardados en `almacen.duckdb` con sus tipos ya definidos, la consulta no depende de que el CSV siga ahí, y `SHOW TABLES` la muestra.

**Respuesta 2 (TODO 1):** con la tabla ya creada, si alguien edita `pedidos.csv`, ¿la tabla `pedidos` se actualiza sola, o hay que volver a cargarla?

Hay que volver a cargarla. `CREATE TABLE AS` copia los datos en ese momento; después, la tabla y el archivo no tienen relación. Por eso la carga es un paso del pipeline que se repite, y uso `CREATE OR REPLACE`.

**Respuesta 3 (TODO 3):** sin el TODO 3, el Paso 3 devuelve 10 filas, una por pedido. ¿Cuántas esperas después de agregar por categoría?

3, una por categoría: electrónica, hogar y ropa.

**Respuesta 4 (TODO 4):** ni `pedidos` ni `clientes` responden por separado "¿cuánto se vendió por ciudad?". ¿Qué instrucción de SQL las combina, y por qué columna?

Un `JOIN` entre `pedidos` y `clientes` por `id_cliente`: el monto está en `pedidos` y la ciudad en `clientes`. Después, `GROUP BY ciudad`.

**Lo que confirmó la salida, TODO por TODO:**

- TODO 1: `SHOW TABLES` pasa de vacío a `pedidos`.
- TODO 2: 10 pedidos.
- TODO 3: electrónica 3148.0 (4 pedidos), hogar 153.0 (3) y ropa 144.0 (3).
- TODO 4: Quito 2324.5, Guayaquil 994.5 y Cuenca 126.0. Suman 3445.0, igual que las categorías: el `JOIN` no perdió pedidos.

Lo que no esperaba: electrónica tiene casi los mismos pedidos que las otras dos y concentra el 91% del monto.

## Durante el ConcepTest

**Tu voto, antes de discutir en pareja** (A, B, C o D):

Sin letra: las opciones se proyectaron en clase y no están en este README. En palabras: la elección depende del tipo de dato y del patrón de consulta, no del tamaño ni de qué herramienta es más nueva.

**Tu razonamiento:**

Mi proyecto sirve de ejemplo. Los conteos por cantón y día son una tabla con columnas fijas y preguntas repetidas, y van a un warehouse. Si tuviera los audios de las llamadas al 911, irían a un data lake. Un mismo equipo puede necesitar los dos.

**Después de discutir en pareja, ¿cambiaste de voto? ¿Por qué?**

No tengo anotada una discusión en pareja. Cambiaría de posición si el costo fuera la restricción principal: con mucho volumen y pocas consultas, guardar archivos en un lake puede convenir aunque los datos sean tabulares.

## Ejercicio 2: ventas por categoría

Solo o en pareja. Archivo: [`starter/ejercicio2_ventas.py`](./starter/ejercicio2_ventas.py), sobre [`starter/ventas.csv`](./starter/ventas.csv) y [`starter/productos.csv`](./starter/productos.csv). Son los mismos pasos del Ejercicio 1, más uno nuevo (TODO 5). Al final, el script imprime una comprobación por TODO: completa los 5 hasta que todas digan `OK`.

```
python3 ejercicio2_ventas.py
```

**Respuesta 1:** en el Paso 3 aparece un `id_producto` que no está en `productos.csv`. ¿Cuál, y qué le pasa a esa venta en el `JOIN` del Paso 4?

`P9`, la venta 6, con 4 unidades. El `JOIN` la descarta porque no hay un producto `P9` con quien unirla: no aparece en ninguna categoría y su monto no se suma.

**Respuesta 2:** el monto total del Paso 4 no incluye esa venta, y la consulta no dio ningún error. ¿Cómo te darías cuenta de esto en un warehouse con millones de filas?

Comparando conteos antes y después del `JOIN`, como en el TODO 5: 12 ventas contra 11. En un warehouse real, eso se deja como una prueba automática que corre en cada carga: filas de entrada igual a filas de salida, o que todo `id_producto` de ventas exista en productos (la prueba `relationships` de dbt). Nadie lo va a ver mirando el total.

**Si terminas antes:** ¿qué tipo de `JOIN` conservaría esa venta en el resultado, y qué valor tendría su `categoria`?

Un `LEFT JOIN` desde `ventas`. La venta se conserva con `categoria` en `NULL`, y su monto también es `NULL`, porque no hay precio.

## Ejercicio 3: el warehouse de tu propio proyecto

Carga el archivo real que tu pipeline orquestado (Semana 4, Sesión 1) genera para tu proyecto a un warehouse de DuckDB propio, y escribe tus primeras consultas. Parte de la plantilla [`plantilla-warehouse/construir_warehouse.py`](./plantilla-warehouse/construir_warehouse.py), que trae los `TODO` marcados en vez del script en blanco: cópiala a `psets/proyecto/warehouse/` y complétala ahí.

### Paso 1: conecta y carga tu archivo (5 minutos)

Reemplaza el nombre del archivo `.duckdb`, la ruta de tu CSV (o el formato que tu proyecto genere) y el nombre de la tabla.

`ecu911.duckdb` y la tabla `raw_emergencias`. El script es [`semana-07-sesion-01/proyecto/warehouse/construir_warehouse.py`](../semana-07-sesion-01/proyecto/warehouse/construir_warehouse.py). Carga el archivo ya limpio de `data/processed/`, y declara los códigos de cantón como texto, porque `read_csv_auto` los leería como número y perdería el cero inicial.

### Paso 2: primera consulta, cuántas filas cargaste (5 minutos)

Confirma que el número de filas coincide con lo que esperabas de tu archivo de origen.

1840 filas, igual que el archivo: 10 cantones por los 184 días de seis meses. El script compara las dos cuentas y termina con error si no coinciden.

### Paso 3: una agregación que responda una pregunta real de tu proyecto (10 minutos)

Elige una columna categórica de tu dataset y agrégala con `GROUP BY`, pensando en una pregunta que de verdad te interese para tu proyecto, no una agregación arbitraria.

```sql
SELECT canton, SUM(n_emergencias) AS emergencias, ROUND(AVG(n_emergencias), 1) AS promedio_diario,
       MIN(n_emergencias) AS minimo, MAX(n_emergencias) AS maximo
FROM raw_emergencias GROUP BY canton ORDER BY emergencias DESC
```

Responde qué cantones concentran la demanda y cuánto varía cada uno entre su día más tranquilo y el más cargado. Quito (43.7%) y Guayaquil (35.8%) suman casi el 80% de las emergencias de la muestra. Quito promedia 2004 por día y Nangaritza 2.4. Por eso la alta demanda se define contra la historia de cada cantón: con un umbral único, solo habría alertas en dos ciudades.

## Antes de la próxima sesión

Ya tienes tus datos en un warehouse y corriste tus primeras consultas.

Pregunta: si mañana necesitas ese mismo tipo de consulta pero con una columna calculada nueva, y la próxima semana alguien más del equipo necesita otra variación de la misma lógica, ¿qué pasa si cada quien la escribe como un SQL nuevo desde cero?

Aparecen varias versiones del mismo cálculo. Una persona incluye los días sin registro y otra no, los números no coinciden, y nadie sabe cuál es el correcto. Si la regla cambia, hay que encontrar y corregir cada copia. La lógica compartida tiene que vivir en un solo lugar, con nombre, versión y pruebas.
