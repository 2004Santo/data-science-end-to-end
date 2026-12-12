# Semana 11, Sesión 1: Gestión y trazabilidad de experimentos: eligiendo el modelo ganador con evidencia

> Objetivo de la sesión: registrar de forma trazable los parámetros, métricas y artefactos de las corridas de entrenamiento de las dos sesiones anteriores, y elegir el modelo final de tu proyecto con esa evidencia.

**Lectura previa de esta sesión:** ["Version Controlling in Practice: Data, ML Model, and Code"](https://towardsdatascience.com/version-controlling-in-practice-data-ml-model-and-code-e13c518067dc/), Towards Data Science.

**Referencia de esta sesión:** [ML Experiment Tracking (documentación oficial de MLflow)](https://mlflow.org/docs/latest/ml/tracking/).

## Requisitos antes de esta sesión

Hoy se agrega una herramienta: MLflow, que registra cada corrida de entrenamiento. Como en un equipo de datos, el registro vive en un servidor de seguimiento (tracking server), no en tu notebook: el Codespace levanta uno en el puerto 5050 cada vez que inicia, y los notebooks lo encuentran por la variable de entorno `MLFLOW_TRACKING_URI`.

Si tu Codespace se creó antes de esta sesión, sincroniza tu fork y reconstruye el contenedor (`Ctrl+Shift+P` o `Cmd+Shift+P` → "Codespaces: Rebuild Container"; en tu laptop, "Dev Containers: Rebuild Container"). Reconstruir instala MLflow y configura el servidor; tus archivos no se pierden. Al terminar, comprueba desde una terminal:

```
bash .devcontainer/verificar.sh
```

Las últimas líneas deben decir `mlflow, version 2.17.2` y `servidor de MLflow: responde en http://127.0.0.1:5050`. Si el servidor no responde (por ejemplo, después de detener y volver a abrir el Codespace sin que arranque), levántalo a mano con `bash .devcontainer/mlflow-server.sh`.

La interfaz de MLflow se abre desde la pestaña **Ports** de VS Code: el puerto 5050, "MLflow (Semana 11)", con el ícono del globo. Ahí ves cada experimento, sus corridas, y puedes compararlas lado a lado.

Los laboratorios de hoy son notebooks, como los de la Semana 10, y la preparación se importa de `preparacion_taxis.py`. El registro (la base de datos del servidor y los modelos guardados) queda en la carpeta `.mlflow/` de la raíz del repositorio, que no se sube (está en `.gitignore`): lo que entregas es el notebook y la tabla de corridas que exporta.

**Si trabajas en tu laptop sin el contenedor (Opción B del README):** instala con `pip install -r requirements.txt` y, en una terminal aparte desde la raíz de tu fork, levanta el mismo servidor con `mlflow server --backend-store-uri sqlite:///.mlflow/mlflow.db --artifacts-destination .mlflow/artefactos --port 5050`. Antes de abrir los notebooks, define la variable `MLFLOW_TRACKING_URI=http://127.0.0.1:5050`. Sin esa variable, MLflow guarda el registro en una carpeta `mlruns` al lado de cada notebook, sin servidor: los notebooks también funcionan, pero cada carpeta tiene su propio registro.

## Antes de empezar

A partir de la lectura previa:

**Según el artículo, ¿qué tres cosas hay que versionar en un proyecto de machine learning, y con qué herramienta versiona el autor cada una?**

El código, los datos y el modelo entrenado. El código se versiona con Git; los datos y los modelos (archivos grandes) con DVC, que guarda en Git solo un archivo pequeño con la huella de cada versión y deja el contenido en un almacenamiento aparte; y los experimentos (parámetros, métricas y modelos de cada corrida) con una herramienta de seguimiento como MLflow.

**¿Por qué no alcanza con Git para versionar los datos?**

Porque Git está hecho para archivos de texto pequeños que cambian por líneas: con archivos de datos de cientos de MB o GB el repositorio se vuelve enorme y lento, cada versión se guarda completa, y los servicios como GitHub tienen límites de tamaño por archivo. Además, un diff línea por línea de un CSV o un binario no dice nada útil.

## Pregunta de apertura

Dos compañeros reportan errores distintos para "el mismo" gradient boosting sobre los mismos datos de taxis. ¿Qué tendrías que saber de cada corrida para descubrir por qué no coinciden?

De cada corrida: la versión exacta de los datos (una huella o hash del archivo), cómo se dividió en entrenamiento y prueba (la semilla o la fecha de corte), los hiperparámetros del modelo y su semilla, la versión del código y de la preparación, y las versiones de las librerías. Si todo eso coincide, el número tiene que coincidir; la primera diferencia que aparezca explica por qué no.

## Ejercicio 1: registrar cada corrida con MLflow

Notebook: [`starter/ejercicio1_registrar_corridas.ipynb`](./starter/ejercicio1_registrar_corridas.ipynb), sobre [`starter/viajes_features.csv`](./starter/viajes_features.csv), con la preparación de [`starter/preparacion_taxis.py`](./starter/preparacion_taxis.py). Entrena el bosque y el gradient boosting de la Semana 10, y después la corrida de un compañero. Los 4 `TODO` son el registro. Córrelo completo una vez antes de tocar nada (**Run All**).

**Respuesta 1 (antes de los TODO):** sin resolver, el notebook entrena los tres modelos e imprime sus errores. ¿Cuál de los dos gradient boosting tiene razón? ¿Qué parte de la salida te permite saberlo, y qué parte no?

Ninguno "tiene razón": los dos números son correctos para su propia división. La salida dice el error de cada uno (1.2754 con la división 42 y 1.1867 con la del compañero), pero sin el registro no dice que las divisiones fueron distintas: el nombre del modelo y los hiperparámetros son los mismos, así que con solo la salida parecería el mismo experimento con dos resultados.

**Respuesta 2 (TODO 2 y 3):** de todo lo que se puede registrar de una corrida, ¿qué crees que explica la diferencia entre los dos gradient boosting? ¿Qué parámetro esperas ver distinto en la tabla del paso 5?

La división de los datos: el compañero usó otra semilla, así que sus 595 viajes de prueba son otros. En la tabla del paso 5 espero ver distinto `semilla_division` (42 contra 7); la huella de los datos y `n_estimators` deberían ser iguales.

**Respuesta 3 (TODO 4):** el registro ya tiene los parámetros y las métricas. ¿Para qué guardar además el modelo entrenado?

Para poder usarlo y verificarlo sin volver a entrenar: cargarlo para servir predicciones, comprobar que reproduce la métrica registrada, compararlo con otro modelo sobre datos nuevos, o volver a una versión anterior si la nueva falla. Las métricas y los parámetros describen el modelo; el artefacto es el modelo.

**Lo que mostró la tabla del paso 5:**

| Corrida | Error en prueba | Semilla de división | Huella de los datos |
|---|---|---|---|
| gradient boosting (compañero) | 1.1867 | 7 | 4800204d50c0 |
| gradient boosting | 1.2754 | 42 | 4800204d50c0 |
| bosque aleatorio | 1.2989 | 42 | 4800204d50c0 |

Mismos datos (misma huella) y mismos hiperparámetros: la única diferencia entre los dos gradient boosting es la semilla de la división.

## Durante el ConcepTest

**Tu voto, antes de discutir en pareja** (A, B, C o D):

Sin letra: las opciones se proyectaron en clase y no están en este README. En palabras: un resultado solo se puede reproducir si quedaron registrados el código, los datos, los parámetros y la división; guardar solo la métrica no alcanza.

**Tu razonamiento:**

Dos corridas con los mismos hiperparámetros pueden dar errores distintos si cambió el archivo de datos o la semilla. Por eso en mi proyecto cada corrida guarda la huella del archivo y la fecha de corte, y al volver a cargar el modelo final la AP salió igual (0.1408).

**Después de discutir en pareja, ¿cambiaste de voto? ¿Por qué?**

No tengo anotada una discusión en pareja. Cambiaría de posición en una prueba rápida que voy a botar; si el número llega a un reporte, tiene que estar registrado.

## Ejercicio 2: comparar con evidencia y elegir

Solo o en pareja. Notebook: [`starter/ejercicio2_comparar_y_elegir.ipynb`](./starter/ejercicio2_comparar_y_elegir.ipynb), sobre el mismo `viajes_features.csv`. Mismo esqueleto del Ejercicio 1, con los cinco modelos de la Semana 10 en un experimento propio. Los pasos 1 a 3 tienen `TODO`; los pasos 4 y 5 solo tienen la comprobación. Complétalos hasta que todas digan `OK`.

**Respuesta 1:** ¿qué modelo quedó primero en el registro, y por cuánto le gana al segundo?

La red neuronal, con 1.1695 en prueba, le gana al gradient boosting (1.2754) por 0.1058. Siguen el bosque (1.2989), Ridge (2.5565) y la línea base (12.5308).

**Respuesta 2:** el paso 5 carga el modelo ganador desde el registro y vuelve a calcular su error. ¿Qué te garantiza que coincida con el número registrado? ¿Qué no te garantiza sobre ese modelo?

Garantiza que el artefacto guardado es el mismo modelo que produjo la métrica, y que con los mismos datos de prueba da el mismo número (1.169505 registrado y reproducido): el registro es consistente y el modelo se puede recuperar. No garantiza que el modelo sea bueno con viajes nuevos, que la diferencia con el segundo no sea suerte de esta división de 595 viajes, ni que los datos de producción se parezcan a los de prueba.

**Respuesta 3:** si mañana alguien cambia una fila de `viajes_features.csv` y vuelve a entrenar, ¿cómo lo notarías mirando solo el registro?

Por la huella de los datos: cambiar una fila cambia el hash MD5 del archivo, así que la corrida nueva tendría un `huella_datos` distinto del de las corridas anteriores. Sin esa huella, solo vería que la métrica cambió, sin saber por qué.

**Si terminas antes:** abre la interfaz de MLflow (pestaña **Ports**, puerto 5050), entra al experimento `tarifa-taxis-comparacion`, selecciona las cinco corridas y compáralas lado a lado con **Compare**. Además del error, ¿qué te dice el registro de la red neuronal que no te diría una tabla escrita a mano?

Todos sus hiperparámetros, incluso los que no escribí (función de activación `relu`, optimizador `adam`, `alpha`, tasa de aprendizaje, tamaño de lote, tolerancia), la semilla de la división, la huella de los datos, cuánto tardó en entrenar (unos 4 s, contra 0.16 s del gradient boosting) y el modelo entrenado como artefacto descargable. Una tabla a mano tendría solo el error.

## Ejercicio 3: el registro de tu proyecto

Usa tu `pipeline_proyecto.py` y los modelos que entrenaste en las dos sesiones de la Semana 10. Esta vez no hay plantilla.

### Entregable 1: `experimentos_proyecto.ipynb`

Un notebook, al lado de tu `pipeline_proyecto.py`, que importe de ahí la preparación y la división y registre en MLflow, en un experimento con el nombre de tu proyecto, una corrida por cada modelo de la Semana 10 (línea base, modelo lineal, ensamblaje, red neuronal). Cada corrida registra:

- Los hiperparámetros del modelo.
- Cómo se dividieron los datos (la semilla, o la fecha de corte si divides por fecha) y la huella del archivo de datos.
- La métrica de tu proyecto en entrenamiento y en prueba, y los segundos de entrenamiento.
- El pipeline entrenado, como artefacto.

Al final, el notebook marca la corrida que eliges como final (`candidato` = `final`), carga su modelo desde el registro y comprueba que reproduce la métrica registrada.

### Entregable 2: `corridas_proyecto.csv`

La tabla de corridas de tu experimento, exportada con `mlflow.search_runs(...).to_csv("corridas_proyecto.csv", index=False)` desde el mismo notebook. Antes de hacer commit, borra las corridas de prueba del experimento de tu proyecto (en la interfaz de MLflow: selecciónalas y **Delete**), reinicia el kernel y corre todo: la tabla tiene que salir de una corrida completa.

### Entregable 3: la decisión

**¿Qué modelo elegiste como final? Escribe su `run_id` y los números del registro que sostienen la decisión.**

Notebook: [`psets/proyecto/modelado/experimentos_proyecto.ipynb`](../../psets/proyecto/modelado/experimentos_proyecto.ipynb); tabla: `corridas_proyecto.csv`.

El gradient boosting, `run_id` `25974711373b49809bf4d0f2df9654a5` (etiqueta `candidato` = `final`; el `run_id` es del servidor local, en otro servidor será otro). Números del registro, AP en prueba: gradient boosting 0.1408, red neuronal 0.1397, logística 0.1246, línea base 0.0637. El gradient boosting queda primero y entrena en 1.5 s contra 5.0 s de la red; su modelo cargado desde el registro reproduce 0.140780 exacto. La diferencia con la red es de 0.001, muy chica, así que el desempate es el tiempo y la explicabilidad (importancias por columna).

**Si otra persona clona tu repositorio, ¿qué necesita para obtener exactamente el mismo número? ¿Qué de eso quedó registrado en MLflow y qué no?**

Necesita el mismo código (`pipeline_proyecto.py` y el notebook en el mismo commit), el mismo archivo de datos (`data/processed/obt_emergencias_muestra.csv`, que no está en Git), la misma fecha de corte y la misma forma de construir la etiqueta, los mismos hiperparámetros y semillas, y las mismas versiones de las librerías (`requirements.txt`).

Quedó en MLflow: los hiperparámetros, la fecha de corte, la huella de los datos (`43aade0fff52`), las filas de entrenamiento y prueba, las métricas y el modelo entrenado. No quedó: el archivo de datos en sí (solo su huella; hay que conseguirlo aparte), el commit del código y las versiones de las librerías (MLflow guarda un `requirements.txt` junto al modelo, pero no lo uso para reproducir), y el registro mismo, que vive en `.mlflow/` y no se sube a Git.

## Antes de la próxima sesión

**Lectura:** ["How Metrics (and LLMs) Can Trick You: A Field Guide to Paradoxes"](https://towardsdatascience.com/how-metrics-and-llms-can-trick-you-a-field-guide-to-paradoxes/), Towards Data Science.

Hoy elegiste el modelo con menor error sobre los 595 viajes de prueba. ¿Cuánto cambiaría ese error si la división hubiera sido otra? ¿Lo viste en algún lado del registro?

No sé cuánto cambiaría, y el registro no lo muestra: cada corrida mide una sola división de 595 viajes. Lo único que se vio fue la corrida del compañero, con otra semilla: el mismo gradient boosting pasó de 1.2754 a 1.1867, una diferencia (0.09) del mismo tamaño que la que separa a la red del gradient boosting. Para saberlo habría que repetir la evaluación con varias divisiones (validación cruzada).
