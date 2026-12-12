# Semana 4, Sesión 2: Calidad de datos, diagnóstico y limpieza de los datos

> Objetivo de la sesión: diagnosticar problemas de calidad en el dataset de tu proyecto (duplicados, valores faltantes, inconsistencias de esquema) y justificar qué estrategia de limpieza aplica a cada uno.

**Lectura previa de esta sesión:** ["An Introduction to Data Quality"](https://medium.com/towards-data-science/an-introduction-to-data-quality-951cc6fe0274), Towards Data Science / Medium.

**Referencia de esta sesión:** *Designing Machine Learning Systems*, Cap. 3, Data Engineering Fundamentals (Chip Huyen).

## Requisitos antes de esta sesión

Confirma que tienes pandas (ya viene en el Codespace; en tu laptop, `pip install -r requirements.txt` desde la raíz del repositorio) y acceso al dataset real de tu proyecto, aunque sea en una versión parcial o de muestra.

Los laboratorios de hoy son notebooks de Jupyter (`.ipynb`), los primeros del curso: un diagnóstico es algo que lees para decidir, no algo que corre solo en el pipeline. En el Codespace, ábrelos desde el explorador de VS Code y, la primera vez, elige el kernel de Python 3.11 (sección "Notebooks y scripts" del README de la raíz del repositorio).

## Antes de empezar

A partir de la lectura previa:

**Según el artículo, ¿por qué un modelo puede entrenar sin ningún error y producir métricas razonables, aunque los datos de entrada tengan problemas serios de calidad?**

Porque el algoritmo solo ve números. No sabe que un 999 es un error o que una fila está repetida: ajusta lo que recibe. Y las métricas se calculan con datos del mismo origen, así que el conjunto de prueba tiene los mismos problemas que el de entrenamiento y los confirma en vez de mostrarlos.

**El artículo distingue varias dimensiones de calidad de datos. ¿Cuál te parece más difícil de detectar solo con un vistazo rápido al dataset, sin código?**

La exactitud: si el valor corresponde a la realidad. Un faltante o un duplicado se pueden ver; una temperatura de 22.1 cuando hubo 25.3 se ve perfectamente normal. Para detectarla hace falta comparar con otra fuente o conocer qué valores son posibles.

## Pregunta de apertura

Tu modelo entrena sin ningún error, y las métricas se ven razonables. ¿Eso significa que los datos de entrada estaban bien?

No. Significa que los datos tenían la forma que el código espera. Una fecha leída con el día y el mes al revés, o un 0 que en realidad es "no se registró", entran sin error y cambian lo que el modelo aprende.

## Ejercicio 1: diagnóstico completo de un archivo de sensores

Notebook: [`starter/ejercicio1_diagnostico.ipynb`](./starter/ejercicio1_diagnostico.ipynb), sobre [`starter/lecturas_sensores.csv`](./starter/lecturas_sensores.csv). Ya lee el archivo, muestra cada paso y guarda el resultado; faltan las líneas que hacen el diagnóstico, marcadas como `TODO 1` a `TODO 4`. Córrelo completo una vez antes de tocar nada (**Run All**).

**Respuesta 1 (TODO 1), antes de ver la solución:** sin el TODO 1, el notebook dice que quedan 10 filas. Mirando el CSV, ¿cuántas esperas que queden después de quitar las filas repetidas, y con qué método de pandas las contarías antes de quitarlas?

8. En el CSV se repiten S2 del 1 de febrero y S4 del 2 de febrero, dos filas de más. Se cuentan con `datos.duplicated().sum()`, que dio 2, y se quitan con `drop_duplicates()`.

**Respuesta 2 (TODO 2 y 3):** `isna()` va a contar 1 temperatura faltante. ¿Cuántas esperas después de convertir `temperatura` a número con `errors="coerce"`, y de dónde sale la diferencia?

2. `isna()` solo ve la celda vacía de S5. La de S3 dice `N/D`, que para pandas es un texto válido; al convertir con `errors="coerce"` queda como faltante. Esa es la diferencia: de 1 a 2.

**Respuesta 3 (TODO 4):** sin el TODO 4, el notebook convierte las fechas con `pd.to_datetime` sin indicar formato. ¿Qué fecha le asignó a S3 (`01/02/2026`) y a S8 (`03/02/2026`)? ¿Apareció algún error?

A S3 le puso 2 de enero y a S8 el 2 de marzo: leyó mes/día. No apareció ningún error ni advertencia. S6 (`02/02/2026`) salió bien solo porque el día y el mes son iguales, lo que hace más difícil notar el problema.

**Lo que confirmó la salida, TODO por TODO:**

- TODO 1: 2 filas duplicadas, quedan 8 de 10.
- TODO 2: `temperatura` es de tipo `object`, no número, y tiene 1 faltante visible.
- TODO 3: 2 faltantes después de convertir.
- TODO 4: con el formato explícito, S3 es el 1 de febrero y S8 el 3 de febrero.

Lo que no esperaba: sin el TODO 4, tres lecturas tomadas en tres días de febrero aparecían repartidas entre enero y marzo, y el notebook terminaba sin ninguna queja.

## Durante el ConcepTest

**Tu voto, antes de discutir en pareja** (A, B, C o D):

Sin letra: las opciones se proyectaron en clase y no están en este README. En palabras: antes de corregir un problema hay que entender por qué existe, porque la estrategia depende de la causa.

**Tu razonamiento:**

Un mismo síntoma pide respuestas distintas. Una fila repetida puede ser una carga doble, y se quita, o dos ventas iguales reales, y se queda. Un faltante puede ser azar o una falla del sensor. Aplicar `dropna()` o rellenar con la media sin mirar puede borrar justo lo que hacía falta saber.

**Después de discutir en pareja, ¿cambiaste de voto? ¿Por qué?**

No tengo anotada una discusión en pareja. Cambiaría de posición si hubiera una regla de limpieza que sirva para cualquier dataset, y los dos ejercicios de hoy ya necesitan criterios distintos.

## Ejercicio 2: pedidos de una tienda

Solo o en pareja. Notebook: [`starter/ejercicio2_pedidos.ipynb`](./starter/ejercicio2_pedidos.ipynb), sobre [`starter/pedidos_tienda.csv`](./starter/pedidos_tienda.csv). Son los mismos pasos del Ejercicio 1 sobre otro archivo, más uno nuevo (TODO 5). La última celda imprime una comprobación por TODO: completa los 5 hasta que todas digan `OK`.

**Respuesta 1:** la columna `monto` usa dos marcadores distintos para un dato que no existe. ¿Cuáles son, y cuántos de ellos contó `isna()` antes de convertir?

`sin dato` y `-`. `isna()` no contó ninguno: dio 0 faltantes en `monto`, porque los dos son texto. Después de `pd.to_numeric(..., errors="coerce")` son 2.

**Respuesta 2:** después de quitar los duplicados, el TODO 5 encuentra un `pedido_id` que todavía aparece dos veces. ¿Por qué `duplicated()` no lo marcó? ¿Qué necesitarías saber del negocio para decidir cuál de las dos filas conservar?

Porque las dos filas de P07 no son iguales: tienen el mismo pedido, fecha y cantidad, pero `monto` 18.40 en una y 19.40 en la otra. `duplicated()` compara todas las columnas. Para decidir necesitaría saber si el pedido se corrigió después de registrarse (vale la última fila), si uno de los montos incluye un recargo, o cuál sistema es la fuente oficial. Sin eso, elegir es adivinar.

**Si terminas antes:** `cantidad` también tiene faltantes, pero `dtypes` la muestra como `float64` aunque todas sus cantidades son enteras. ¿Por qué?

Porque un entero común de numpy (`int64`) no tiene cómo representar un faltante. Al encontrar celdas vacías, pandas las guarda como `NaN`, que es un decimal, y convierte toda la columna a `float64`: 2 pasa a ser 2.0. Con el tipo `Int64` de pandas, que sí acepta nulos, se conservan los enteros.

## Ejercicio 3: diagnóstico del dataset de tu proyecto

Copia la plantilla [`plantilla-diagnostico/diagnostico_proyecto.ipynb`](./plantilla-diagnostico/diagnostico_proyecto.ipynb) a `psets/proyecto/calidad/`. Ahí corres sobre tu propio dataset las mismas verificaciones de los Ejercicios 1 y 2 (`duplicated()`, `isna()`, `dtypes`, conversión con `errors="coerce"`, revisión manual de formatos mezclados), y documentas lo que encuentres en las celdas de texto, debajo de la verificación que lo muestra.

El resultado de hoy es el diagnóstico documentado y justificado, no todavía la limpieza completa implementada: antes de corregir hay que entender qué se está corrigiendo y por qué, como muestra el ConcepTest de esta sesión. La limpieza que decidas aquí pasa a un script de tu pipeline en la Semana 7.

### Paso 1: corre las verificaciones (10 minutos)

Reemplaza la ruta del archivo y corre las celdas de código de cada sección. En la sección de esquema, agrega las conversiones que necesiten tus columnas, adaptando el código de los Ejercicios 1 y 2.

### Paso 2: revisa manualmente lo que el código no captura solo (5 minutos)

Duplicados, faltantes y tipos se detectan con código; los formatos mezclados (fechas, categorías escritas de más de una forma, unidades distintas) muchas veces requieren mirar los valores distintos de una columna (`datos["columna"].unique()`) para notarlos. La celda de valores faltantes ya los muestra para cada columna de texto.

### Paso 3: documenta el diagnóstico (5 minutos)

Responde las preguntas de cada sección del notebook. Para cada problema encontrado, documenta la estrategia que aplicarías y por qué, no solo que el problema existe. Antes de hacer commit, reinicia el kernel y corre todo.

**Ruta de tu notebook de diagnóstico en tu fork:**

[`semana-07-sesion-01/proyecto/calidad/diagnostico_proyecto.ipynb`](../semana-07-sesion-01/proyecto/calidad/diagnostico_proyecto.ipynb). Analiza seis meses de muestra (1840 filas). No hay duplicados ni faltantes visibles, pero sí 11 días sin registro guardados como 0: 7 de Cuenca en mayo de 2022 y 4 de La Concordia en abril y mayo de 2026. Además, los códigos de cantón pierden el cero inicial si se leen como número.

## Antes de la próxima sesión

Ya diagnosticaste los problemas de calidad de tu dataset.

Pregunta: ¿cómo decides, con evidencia y no solo con intuición, qué variables de ese dataset ayudan a predecir lo que tu proyecto necesita predecir, y cuáles solo parecen ayudar?

Explorando antes de modelar: mirar la relación de cada variable con el objetivo (correlación, promedios por grupo) y comprobar que exista en el momento de predecir. La prueba final es entrenar con y sin ella y comparar el error en datos que el modelo no vio. Si solo mejora en entrenamiento, parecía ayudar.
