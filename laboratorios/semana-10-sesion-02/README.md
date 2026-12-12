# Semana 10, Sesión 2: Entrenamiento y comparación de modelos II: ¿ensamblaje, red neuronal simple o un LLM?

> Objetivo de la sesión: comparar, sobre el problema de tu proyecto, un modelo de ensamblaje, una red neuronal simple entrenada con una librería de alto nivel y un LLM usado vía prompting, y decidir cuál conviene según desempeño, costo y explicabilidad.

**Lectura previa de esta sesión:** ["Machine Learning vs LLM: Differences, Applications & Impact"](https://www.neuralconcept.com/post/ml-vs-llm-key-differences-applications-engineering-impact), Neural Concept.

**Referencia de esta sesión:** [Neural network models, supervised (documentación oficial de scikit-learn)](https://scikit-learn.org/stable/modules/neural_networks_supervised.html).

## Requisitos antes de esta sesión

- Nada nuevo que instalar: la red neuronal es `MLPRegressor`, de scikit-learn.
- Acceso a un LLM de chat (ChatGPT, Claude, Gemini u otro; la versión gratuita alcanza), para el Ejercicio 2.
- La tabla de resultados de tu proyecto de la sesión pasada, y tu `pipeline_proyecto.py`.

Como la sesión pasada, los laboratorios son notebooks que importan la preparación de un script (`preparacion_taxis.py` en los Ejercicios 1 y 2, tu `pipeline_proyecto.py` en el 3).

## Antes de empezar

A partir de la lectura previa:

**Según el artículo, ¿para qué tipo de datos y de problema conviene el aprendizaje automático clásico, y para cuál un LLM?**

El aprendizaje automático clásico conviene para datos estructurados (tablas con columnas numéricas y categóricas) y problemas bien definidos de predicción, clasificación o regresión, sobre todo cuando hay datos etiquetados propios, se necesita precisión, bajo costo por predicción y explicabilidad. Un LLM conviene para datos no estructurados (texto, lenguaje), tareas abiertas o generativas y cuando no hay datos etiquetados para entrenar.

**El artículo compara las dos opciones en datos, costo y explicabilidad. ¿Cuál de esas tres diferencias pesa más para tu proyecto?**

Los datos. Mi proyecto es una tabla de conteos diarios por cantón con años de historia etiquetable; un modelo clásico entrenado con esos datos aprende los patrones propios de cada cantón (escala, ciclo semanal, feriados), que un LLM no conoce. El costo y la explicabilidad también apuntan al modelo clásico, pero la diferencia de fondo es que el problema es tabular y numérico.

## Pregunta de apertura

Para estimar la tarifa de un viaje, podrías entrenar un ensamblaje, entrenar una red neuronal o escribirle a un LLM los datos del viaje y pedirle un número. ¿Qué tendrías que medir de cada opción, además del error, para decidir cuál usar en la app de taxis?

Además del error: el costo de entrenar y de cada predicción, la latencia (la tarifa se muestra en el momento de pedir), la consistencia (que el mismo viaje dé siempre la misma tarifa), la explicabilidad (poder justificar el precio al pasajero o al conductor), y la dependencia de un proveedor externo y de mandarle datos de los viajes.

## Ejercicio 1: una red neuronal frente al ensamblaje

Notebook: [`starter/ejercicio1_red_neuronal.ipynb`](./starter/ejercicio1_red_neuronal.ipynb), sobre [`starter/viajes_features.csv`](./starter/viajes_features.csv). Ya entrena el gradient boosting de la sesión pasada con la misma preparación y la misma división, importadas de [`starter/preparacion_taxis.py`](./starter/preparacion_taxis.py). Los 3 `TODO` son la red neuronal, cuántos parámetros aprendió y qué columnas usa más el ensamblaje. Córrelo completo una vez antes de tocar nada (**Run All**).

**Respuesta 1 (TODO 1):** sin resolver, la red sale peor que el ensamblaje y aparece una advertencia `ConvergenceWarning`. ¿Qué crees que significa? ¿Qué esperas al dejarla entrenar hasta 1000 iteraciones?

Que el optimizador llegó al máximo de iteraciones (200 por defecto) sin que la pérdida dejara de mejorar: la red no terminó de aprender. Con 1000 iteraciones espero que converja y mejore; así pasó: se detuvo sola en 692 iteraciones y bajó a 1.1695 en prueba, mejor que el gradient boosting (1.2754).

**Respuesta 2 (TODO 2):** una capa oculta de 64 neuronas recibe las 25 columnas preparadas y entrega una tarifa. ¿Cuántos números tiene que aprender?

25 × 64 pesos de entrada a la capa oculta + 64 sesgos de la capa oculta + 64 × 1 pesos de la capa oculta a la salida + 1 sesgo de salida = 1600 + 64 + 64 + 1 = 1729 números.

**Respuesta 3 (TODO 3):** ¿qué columna esperas que el ensamblaje use más? Si la app le muestra al conductor por qué la tarifa estimada es 70 dólares, ¿cuál de los dos modelos te permite responder?

La distancia, y así fue (0.98 de la importancia). El gradient boosting permite responder: sus importancias dicen qué columnas usa, y en un viaje de 70 dólares se ve que pesa `es_tarifa_fija` (es la segunda columna, 0.012). La red neuronal, con 1729 números sin significado individual, no permite dar una explicación así.

**Lo que confirmó la salida, TODO por TODO:**

- Gradient boosting: 1.0705 en entrenamiento, 1.2754 en prueba, 0.17 s.
- TODO 1: la red neuronal con 1000 iteraciones converge en 692: 1.0882 en entrenamiento, 1.1695 en prueba, 2.3 s (unas 13 veces más lenta que el ensamblaje).
- TODO 2: la red aprendió 1729 parámetros.
- TODO 3: las 3 columnas más importantes del ensamblaje son `distancia_km` (0.9824), `es_tarifa_fija` (0.0120) y `es_hora_pico` (0.0028).

## Durante el ConcepTest

**Tu voto, antes de discutir en pareja** (A, B, C o D):

Sin letra: las opciones se proyectaron en clase y no están en este README. En palabras: se elige el modelo más simple que cumple, y el error es solo uno de los criterios; también cuentan el costo, la explicación y que responda siempre lo mismo.

**Tu razonamiento:**

En los 595 viajes de prueba la red tuvo un error de 1.17 y el gradient boosting de 1.28: 11 centavos por viaje. A cambio, la red tiene 1729 parámetros sin significado individual y tarda más en entrenar. En un dataset tabular de pocos miles de filas, esa diferencia puede no pagar lo que se pierde en explicación.

**Después de discutir en pareja, ¿cambiaste de voto? ¿Por qué?**

No tengo anotada una discusión en pareja. Cambiaría de posición si los datos fueran imágenes, audio o texto: ahí una red aprovecha una estructura que un ensamblaje de árboles no ve.

## Ejercicio 2: tres soluciones sobre los mismos 20 viajes

Solo o en pareja. Notebook: [`starter/ejercicio2_tres_soluciones.ipynb`](./starter/ejercicio2_tres_soluciones.ipynb), sobre el mismo `viajes_features.csv`. Los pasos 1 a 3 tienen `TODO`; los pasos 4 y 5 solo tienen la comprobación.

1. Completa los `TODO` 1 a 3 y corre las celdas hasta la que escribe `prompt_llm.txt`: 30 viajes con su tarifa como ejemplos y 20 viajes sin tarifa.
2. Copia `prompt_llm.txt` completo en un LLM de chat. Guarda los 20 números que responda, uno por línea, en `respuestas_llm.txt`, en la carpeta `starter`.
3. Completa los pasos 4 y 5 y corre sus celdas y la de la comprobación hasta que todas digan `OK`. Los modelos ya están entrenados en el kernel: no hace falta volver a correr las celdas de arriba. Para el paso 5, busca el precio por millón de tokens de entrada del modelo que usaste en la página de precios de su proveedor.

**Respuesta 1:** ¿qué LLM usaste? Completa la tabla con los números de tu corrida.

Claude Opus 5.5 (Anthropic), con el prompt de `prompt_llm.txt` tal cual; sus 20 números están en `starter/respuestas_llm.txt`.

| | Error en los 20 viajes | Costo de entrenar | Costo de 10 000 viajes al mes | ¿Puedes explicar una predicción? |
|---|---|---|---|---|
| Gradient boosting | 0.8957 (1.2754 en los 595) | 0.17 s de CPU, prácticamente 0 dólares | Prácticamente 0: cada predicción es microsegundos de CPU | En parte: `feature_importances_` dice que usa sobre todo la distancia (0.98) y la tarifa fija (0.012); se puede inspeccionar cada árbol |
| Red neuronal | 0.9637 (1.1695 en los 595) | 2.3 s de CPU (692 iteraciones), prácticamente 0 dólares | Prácticamente 0 | Difícil: 1729 números sin significado individual |
| LLM | 1.2875 | 0: no se entrena, aprende de 30 ejemplos en el prompt | 1.45 dólares al mes (726 tokens por prompt de 20 viajes, 500 prompts, 4 dólares por millón de tokens de entrada; sin contar salida) | Puede escribir una explicación, pero no hay garantía de que describa cómo llegó al número |

**Respuesta 2:** corre el mismo prompt otra vez, en una conversación nueva. ¿Te dio los mismos 20 números? ¿Qué problema le trae eso a una app que le cobra al pasajero?

No. Con el mismo prompt en una conversación nueva, solo 3 de los 20 números fueron iguales, justo los tres viajes de tarifa fija de 70.00. En los otros 17 la diferencia llegó hasta 1.50 dólares (38.50 la primera vez, 37.00 la segunda), con un promedio de 0.43 en los 20. El error medio también cambió, de 1.2875 a 1.0895.

Para la app es un problema serio: dos pasajeros que piden el mismo viaje verían precios distintos, y el mismo pasajero podría cerrar y volver a abrir la app hasta que le salga más barato. Tampoco se podría reproducir una tarifa ante un reclamo, ni probar el sistema con un resultado esperado. Los otros dos modelos devuelven siempre el mismo número para la misma entrada.

**Respuesta 3:** busca en tus 20 respuestas la peor predicción del LLM. ¿Qué tiene de particular ese viaje? ¿Lo habría aprendido el ensamblaje con las 2380 filas de entrenamiento?

La peor fue el viaje de JFK Airport a JFK Airport de 1.01 km a las 18 h en efectivo: la tarifa real fue 11.46 y el LLM dijo 7.20 (4.26 de error). Es un viaje raro: origen y destino en el aeropuerto con una distancia muy corta, sin ningún ejemplo parecido entre los 30 del prompt, así que el LLM aplicó la tarifa por kilómetro de un viaje urbano corto. El ensamblaje, con 2380 viajes de entrenamiento, tiene más viajes que salen o llegan a JFK y estimó 12.74, mucho más cerca.

**Si terminas antes:** el error en los 20 viajes de muestra no es el mismo que en los 595 de prueba. ¿Por qué no se mide el LLM sobre los 595, y qué tan confiable es una comparación sobre 20?

Porque cada consulta al LLM cuesta y tarda, y el prompt tiene un límite práctico de filas: medirlo sobre los 595 son 30 prompts que hay que pegar a mano. Con 20 viajes la comparación es poco confiable: un solo viaje raro (como el de JFK a JFK) mueve el promedio varias décimas, y el orden entre modelos puede cambiar con otra muestra de 20. Sirve como prueba rápida, no para decidir.

## Ejercicio 3: ¿qué solución conviene para tu proyecto?

Usa tu pipeline y la tabla de resultados de la sesión pasada. Esta vez no hay plantilla.

### Entregable 1: `comparar_proyecto.ipynb`

Un notebook, al lado de tu `pipeline_proyecto.py`, que importe de ahí tu preparación y tu división, y entrene el mejor ensamblaje de la sesión pasada y una red neuronal simple (`MLPRegressor` o `MLPClassifier`), y registre para cada uno la métrica de prueba, los segundos de entrenamiento y, para la red, la cantidad de parámetros.

### Entregable 2: la prueba del LLM

Elige 10 filas de tu conjunto de prueba y escribe un prompt con algunas filas de entrenamiento como ejemplos, como el de `prompt_llm.txt`. Pásalo a un LLM y registra su métrica sobre esas 10 filas, junto con la de tus dos modelos sobre las mismas 10. Si tu problema no se puede plantear así (por ejemplo, porque cada predicción necesita una historia larga), explica por qué; eso también es una respuesta.

### Entregable 3: la decisión

Una tabla con las tres opciones (métrica, costo, explicabilidad) y un párrafo que diga cuál usarías en tu proyecto y por qué, con los números de tu tabla.

Notebook: [`proyecto/comparar_proyecto.ipynb`](./proyecto/comparar_proyecto.ipynb), con las tres opciones ya medidas. Importa `pipeline_proyecto.py`: para volver a correrlo, copia el notebook y `respuestas_llm_proyecto.txt` a `psets/proyecto/modelado/`.

| | AP en prueba (4240 filas) | AP / Brier en 10 filas | Costo | Explicabilidad |
|---|---|---|---|---|
| Gradient boosting | 0.1408 | 0.582 / 0.349 | 2.6 s para entrenar; predecir es gratis | Importancias por columna, árboles inspeccionables |
| Red neuronal (64 neuronas) | 0.1397 | 0.560 / 0.339 | 6.1 s para entrenar, 1665 parámetros | Casi nula |
| LLM (prompt con 40 ejemplos) | no se puede medir sobre 4240 | 0.678 / 0.307 (Claude Opus 5.5, respuestas en [`proyecto/respuestas_llm_proyecto.txt`](./proyecto/respuestas_llm_proyecto.txt)) | ~934 tokens por prompt de 10 cantones; 221 cantones al día ≈ 2.58 dólares al mes de entrada | Texto libre, sin garantía |

En las 10 filas el LLM quedó mejor que los dos modelos, pero con 4 casos positivos un solo cantón cambia el orden, y sus probabilidades van de 0.07 a 0.17: con umbral 0.5 ninguno de los tres detecta un caso (6 aciertos de 10, los 6 negativos). Parte de la ventaja en Brier viene de la muestra: tiene 40% de casos positivos, cuando en la prueba completa son el 6%, y eso favorece a quien responde con probabilidades más altas. No alcanza para elegirlo.

Usaría el gradient boosting. Empata con la red en prueba (AP 0.141 contra 0.140) y entrena en menos de la mitad del tiempo, pero sobre todo se puede explicar: el ECU 911 tiene que justificar por qué un cantón recibe una alerta de alta demanda. El LLM no tiene sentido para este problema: la etiqueta depende del P90 propio de cada cantón y día de la semana, que se calcula con años de historia, y en un prompt solo caben unas decenas de filas; además da probabilidades distintas en cada consulta (al repetir el prompt cambiaron 8 de las 10), y una alerta operativa necesita ser reproducible.

## Antes de la próxima sesión

**Lectura:** ["Version Controlling in Practice: Data, ML Model, and Code"](https://towardsdatascience.com/version-controlling-in-practice-data-ml-model-and-code-e13c518067dc/), Towards Data Science.

Dos compañeros reportan errores distintos para "el mismo" gradient boosting sobre los mismos datos de taxis. ¿Qué tendrías que saber de cada corrida para descubrir por qué no coinciden?

El código exacto (versión del notebook y del pipeline), los datos exactos (qué archivo y qué versión, por ejemplo con una huella o hash), cómo se dividieron (la semilla o la fecha de corte), los hiperparámetros del modelo y su semilla, y las versiones de las librerías (scikit-learn, numpy). Si cualquiera de esas cosas cambia, el error puede cambiar.
