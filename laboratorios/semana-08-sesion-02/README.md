# Semana 8, Sesión 2: Exploración y visualización de datos

> Objetivo de la sesión: explorar el dataset de tu proyecto con estadística descriptiva y visualizaciones para identificar patrones, outliers y supuestos que romperían un modelo antes de entrenarlo.

**Lectura previa de esta sesión:** ["A Data Scientist's Essential Guide to Exploratory Data Analysis"](https://towardsdatascience.com/a-data-scientists-essential-guide-to-exploratory-data-analysis-25637eee0cf6/), Towards Data Science.

**Referencia de esta sesión:** [Machine Learning Zoomcamp, Módulo 1 (DataTalksClub)](https://github.com/DataTalksClub/machine-learning-zoomcamp).

## Requisitos antes de esta sesión

pandas y matplotlib ya vienen en el Codespace. En tu laptop, instálalos con `pip install -r requirements.txt` desde la raíz del repositorio. Verifica con:

```
python3 -c "import matplotlib; print(matplotlib.__version__)"
```

Los laboratorios de hoy son notebooks de Jupyter, como el diagnóstico de la Semana 4: cada gráfico aparece debajo de la celda que lo dibuja. Una exploración se lee para decidir qué hacer con los datos; por eso va en un notebook y no en un script.

## Antes de empezar

A partir de la lectura previa:

**Según el artículo, ¿qué preguntas responde la exploración de datos antes de entrenar cualquier modelo?**

Qué contienen los datos y si sirven para el problema: cuántas filas y columnas hay y de qué tipo, cuántos faltantes, cómo se distribuye cada variable, qué valores atípicos o imposibles aparecen, y qué relación tienen las variables con el objetivo y entre sí. Con eso se decide qué limpiar, qué transformar y qué supuestos del modelo se rompen antes de entrenar.

**El artículo distingue la exploración de una sola variable de la exploración de la relación entre dos. ¿Qué herramienta propone para cada una?**

Para una sola variable (análisis univariado): estadística descriptiva, histogramas y diagramas de caja. Para la relación entre dos (bivariado): gráficos de dispersión y la matriz de correlación si son numéricas, y comparaciones por grupo (promedios por categoría, boxplots por grupo) si una es categórica.

## Pregunta de apertura

Entrenas un modelo que predice la tarifa de un viaje en taxi. Sin que lo sepas, 15 de los 3000 viajes tienen una tarifa de 999.99 por un error de captura. ¿Qué le pasa al modelo? ¿Lo notarías mirando solo su resultado final?

Las 15 tarifas de 999.99 tiran de la recta hacia arriba: un modelo que minimiza el error cuadrático les da muchísimo peso, así que los coeficientes se distorsionan y el modelo sobreestima las tarifas normales. Mirando solo el resultado final (un MAE o un R²) no lo notarías: verías un error más alto de lo esperado, sin saber por qué. Solo se ve mirando los datos (el máximo de `describe()`, el histograma) o los residuos.

## Ejercicio 1: resumen, distribución y atípicos

Notebook: [`starter/ejercicio1_explorar.ipynb`](./starter/ejercicio1_explorar.ipynb), sobre [`starter/viajes_taxi.csv`](./starter/viajes_taxi.csv): 3000 viajes en taxi de Nueva York, con fecha y hora de inicio, zona de origen y de destino, distancia, duración, pasajeros, método de pago, tarifa y propina. Ya lee el archivo y arma los gráficos; faltan 4 `TODO`. Córrelo completo una vez antes de tocar nada (**Run All**).

**Respuesta 1 (TODO 1), antes de ver la solución:** en `describe()`, ¿qué dos valores de la tabla te harían sospechar de un error sin necesidad de graficar nada?

El máximo de `tarifa` (999.99) y el mínimo de `duracion_min` (−74). Una tarifa de 999.99 está muy lejos del percentil 75 (32.55) y parece un valor de relleno, y una duración negativa es imposible. También la desviación estándar de la tarifa (70.99) es mayor que su media (31.39), señal de que unos pocos valores extremos la están inflando.

**Respuesta 2 (TODO 2):** mira el histograma después del TODO 2. ¿Por qué casi todo el histograma queda comprimido a la izquierda?

Porque las 15 tarifas de 999.99 estiran el eje x hasta 1000. Con 50 barras, cada barra cubre unos 20 USD, así que casi todos los viajes (el 75% cuesta 32.55 o menos) caen en las primeras barras y el resto del gráfico queda vacío, salvo una barra pequeña en 999.99. El boxplot muestra lo mismo: la caja es una línea aplastada abajo.

**Respuesta 3 (TODO 3 y 4):** la regla del IQR marca más de 300 viajes con tarifa atípica. ¿Esperas que todos sean errores? ¿Cómo lo averiguarías?

No. El IQR solo dice que un valor es poco común, no que esté mal. Lo averiguo mirando qué tienen en común los atípicos (`value_counts` de la tarifa, origen y destino). De los 334 atípicos, solo 15 son errores (tarifa 999.99). 302 tienen una tarifa exacta de 70 en viajes entre JFK y Manhattan, que es la tarifa fija del aeropuerto, y los 17 restantes son viajes largos y reales (18.8 a 24.4 km, tarifas de 61 a 78).

**Lo que confirmó la salida, TODO por TODO:**

- TODO 1: `describe()` muestra el máximo de `tarifa` en 999.99 (percentil 75 de 32.55, desviación estándar de 70.99 frente a una media de 31.39) y el mínimo de `duracion_min` en −74. Faltan 120 `pasajeros` y 60 `metodo_pago`.
- TODO 2: en el histograma casi todos los viajes quedan en las primeras barras y aparece una barra aislada en 999.99.
- TODO 3: Q1 = 13.99, Q3 = 32.55, IQR = 18.56 y límite superior de 60.40. Marca 334 viajes sobre el límite.
- TODO 4: de los 334, 15 son el error de captura (999.99), 302 tienen la tarifa exacta de 70.00 y 17 son otros viajes largos. Aparte, hay 10 duraciones negativas. Errores confirmados: 15 + 10 = 25 filas.

## Durante el ConcepTest

**Tu voto, antes de discutir en pareja** (A, B, C o D):

Sin letra: las opciones se proyectaron en clase y no están en este README. En palabras: un valor atípico se investiga antes de quitarlo; ser raro no es lo mismo que estar mal.

**Tu razonamiento:**

La regla del IQR marcó 334 viajes y solo 15 eran errores (la tarifa de 999.99). Otros 302 eran la tarifa fija de 70 dólares entre JFK y Manhattan. Si los hubiera borrado todos, el modelo no habría visto nunca una de las reglas de precio más claras del dataset.

**Después de discutir en pareja, ¿cambiaste de voto? ¿Por qué?**

No tengo anotada una discusión en pareja. Cambiaría de posición si los atípicos no tuvieran nada en común y no hubiera forma de explicarlos; aun así los marcaría antes de borrarlos.

## Ejercicio 2: relaciones entre variables

Solo o en pareja. Notebook: [`starter/ejercicio2_relaciones.ipynb`](./starter/ejercicio2_relaciones.ipynb), sobre el mismo `viajes_taxi.csv`. Quita solo los errores que el Ejercicio 1 ya confirmó y completa los 5 `TODO`: dispersión de distancia contra tarifa, propina por método de pago, correlaciones con la tarifa, y pasajeros vacíos o en 0. La última celda imprime una comprobación por TODO: completa los 5 hasta que todas digan `OK`.

**Hallazgo 1: qué muestra el gráfico de distancia contra tarifa, además de la tendencia general.**

Además de la diagonal (correlación de 0.96), hay una línea horizontal en 70 USD: 300 viajes entre JFK y Manhattan que pagan la tarifa fija del aeropuerto sin importar la distancia. También hay una columna vertical en distancia 0: 25 viajes que duran entre 3.9 y 81 minutos y cobran tarifa (mediana 25.18) sin registrar kilómetros, lo que apunta a un fallo del medidor de distancia. Un modelo que solo use la distancia se equivoca en ambos grupos.

**Hallazgo 2: qué pasa con la propina según el método de pago, y si crees que describe a los pasajeros o al sistema que registra los datos.**

Los 888 viajes en efectivo tienen propina 0 (100%), mientras que con tarjeta (2027 viajes) la propina promedio es 4.73 y ningún viaje tiene propina 0. Describe al sistema, no a los pasajeros: las propinas en efectivo no se registran. Además, 60 viajes no tienen método de pago.

**Hallazgo 3: la duración tiene una correlación con la tarifa tan alta como la distancia. Si el modelo tiene que estimar la tarifa en el momento en que alguien pide el taxi, ¿puede usar la duración?**

No. Su correlación con la tarifa es 0.96, igual que la distancia, pero la duración solo se conoce al terminar el viaje. Usarla sería fuga de información: el modelo se vería muy bien en las pruebas y fallaría en producción. Lo mismo pasa con la propina (0.63). La distancia estimada de la ruta sí se puede calcular al pedir el taxi.

## Ejercicio 3: explora el dataset de tu proyecto

Usa el archivo que tu pipeline de la Semana 7 deja listo para modelar. Copia la plantilla [`plantilla-eda/explorar_proyecto.ipynb`](./plantilla-eda/explorar_proyecto.ipynb) a `psets/proyecto/modelado/`: el notebook es tu entregable, con el código, lo que mostró y lo que concluyes en el mismo lugar.

### Paso 1: resumen y variable objetivo (5 minutos)

Reemplaza la ruta del archivo y el nombre de la columna que tu modelo va a predecir. Corre los pasos 1 a 3: filas, columnas, faltantes por columna, la distribución del objetivo y cuántos atípicos marca el IQR.

### Paso 2: relaciones (10 minutos)

Completa el paso 4: la relación entre tu objetivo y la variable que esperas que más influya.

### Paso 3: tres hallazgos que afectarían el modelado (10 minutos)

En el paso 5 del notebook, para cada hallazgo: una celda de código con el número o el gráfico que lo confirma, y debajo, en la celda de texto, qué encontraste y qué cambia en el modelo por su causa (una fila que quitas, una columna que no puedes usar, una variable que hay que transformar). Antes de hacer commit, reinicia el kernel y corre todo.

**Ruta de tu notebook de exploración en tu fork:**

[`psets/proyecto/modelado/explorar_proyecto.ipynb`](../../psets/proyecto/modelado/explorar_proyecto.ipynb). Lee la muestra de la OBT del PSet 2 (`data/processed/obt_emergencias_muestra.csv`, 10 cantones, 18.880 filas × 16 columnas) con `obj_n_emergencias_t3` como objetivo.

## Antes de la próxima sesión

**Lectura:** ["Feature Engineering that Makes Business Sense"](https://towardsdatascience.com/feature-engineering-that-makes-business-sense-419b9403236e/), Towards Data Science.

La tarifa fija de JFK y la hora del día no existen como columnas del dataset de taxis. ¿Cómo le darías esa información a un modelo?

Creando columnas nuevas a partir de las que sí existen. La tarifa fija: una columna `es_tarifa_fija` que vale 1 cuando el viaje va de JFK a una zona de Manhattan o al revés (sale de `zona_origen` y `zona_destino`). La hora: se extrae de `fecha_hora_inicio` (hora, día de la semana, fin de semana, hora pico), y la hora se codifica como ciclo con seno y coseno para que la 23 quede cerca de la 0.
