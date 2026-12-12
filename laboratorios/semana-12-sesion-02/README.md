# Semana 12, Sesión 2: Despliegue de modelos como servicio de predicción

> Objetivo de la sesión: exponer el modelo entrenado de tu proyecto como un servicio de predicción mediante una API, empaquetado en un contenedor, con pruebas de su contrato de entrada y salida.

**Lectura previa de esta sesión:** ["Journey to Full-Stack Data Scientist: Model Deployment"](https://towardsdatascience.com/journey-to-full-stack-data-scientist-model-deployment-f385f244ec67/), Towards Data Science.

**Referencia de esta sesión:** [Machine Learning Zoomcamp, Módulo 5 (DataTalksClub)](https://github.com/DataTalksClub/machine-learning-zoomcamp).

## Requisitos antes de esta sesión

Nada nuevo que instalar: FastAPI y uvicorn ya llegaron con el contenedor reconstruido la sesión pasada. Los laboratorios de hoy son scripts y un `Dockerfile`. El servicio escucha en el puerto 8000: cuando lo levantes, aparece en la pestaña **Ports** como "Servicio de predicción (Semana 12)", y su documentación interactiva queda en la ruta `/docs` de ese puerto.

## Antes de empezar

A partir de la lectura previa:

**Según el artículo, ¿qué pasos separan un modelo entrenado en un notebook de un modelo que otra aplicación puede usar?**

Guardar el modelo entrenado en un archivo (serializarlo, con pickle o joblib) junto con su preprocesamiento; escribir una aplicación que lo cargue y exponga una ruta de predicción (una API con Flask o FastAPI) que reciba los datos de entrada, los prepare igual que en el entrenamiento y devuelva la predicción; empaquetar esa aplicación con sus dependencias en un contenedor de Docker; y desplegar el contenedor en un servidor o en la nube, donde otras aplicaciones lo llaman por HTTP.

**¿Para qué usa el artículo un contenedor, si el servicio ya corre en la máquina de quien lo escribió?**

Para que el servicio corra igual en cualquier máquina: el contenedor lleva el sistema, la versión de Python y las versiones exactas de las librerías (scikit-learn, pandas) con que se entrenó el modelo. Así no depende de lo que esté instalado en el servidor de destino ("en mi máquina funciona"), se puede mover a la nube o escalar con varias copias, y quien lo despliega no necesita saber cómo se armó el ambiente.

## Pregunta de apertura

La sesión pasada, la app leía las tarifas de una tabla calculada de noche. Cuando un pasajero escribe un destino que no estaba reservado, no hay ninguna fila que leer. ¿Qué tendría que existir para que la app le pregunte al modelo en ese momento, y qué le mandaría?

Un servicio de predicción en línea: el modelo cargado una vez detrás de una API, con una ruta (`/predecir`) que reciba el viaje en el momento y responda la tarifa en la misma respuesta. La app le mandaría lo que sabe antes del viaje, como JSON: fecha y hora de inicio, zona de origen, zona de destino, distancia, pasajeros y método de pago; el servicio calcularía las demás features igual que en el entrenamiento.

## Ejercicio 1: la tarifa, como servicio

Carpeta: [`starter/ejercicio1/`](./starter/ejercicio1/). [`servicio.py`](./starter/ejercicio1/servicio.py) es una API de FastAPI con dos rutas: `/salud`, que dice si el servicio está vivo y tiene su modelo, y `/predecir`, que recibe un viaje como JSON y devuelve la tarifa estimada. El viaje llega como lo conoce la app (fecha y hora, zonas, distancia, pasajeros, método de pago), y [`features_taxis.py`](./starter/ejercicio1/features_taxis.py) calcula el resto de las features igual que se calcularon para entrenar. [`test_servicio.py`](./starter/ejercicio1/test_servicio.py) prueba la API sin levantarla, y el [`Dockerfile`](./starter/ejercicio1/Dockerfile) la empaqueta. Los 5 `TODO`: el esquema de entrada, la predicción, dos pruebas y el comando del contenedor.

Desde la carpeta del ejercicio, corre todo una vez antes de tocar nada:

```
python entrenar.py
pytest -v
uvicorn servicio:app --port 8000
```

Con el servicio levantado, abre el puerto 8000 desde la pestaña **Ports**, agrega `/docs` a la dirección y prueba `/predecir` con **Try it out**. También desde otra terminal:

```
curl -X POST localhost:8000/predecir -H "Content-Type: application/json" -d '{"fecha_hora_inicio": "2026-11-05 08:30", "zona_origen": "Midtown", "zona_destino": "JFK Airport", "distancia_km": 26.4, "pasajeros": 2, "metodo_pago": "tarjeta"}'
```

**Respuesta 1 (antes de los TODO):** sin resolver, `/salud` dice que el modelo está cargado, `/predecir` responde 200 y `pytest` dice `3 passed`. ¿Qué de esa salida debería preocuparte?

Que todo "funcione" sin que nada se haya comprobado. `/predecir` respondía 200 con `{"tarifa_estimada": 0.0}` para cualquier viaje: la tarifa estaba fija en 0.0 y el modelo nunca se llamaba, y el esquema solo pedía las dos zonas, así que aceptaba viajes sin fecha. Las 3 pruebas pasaban porque las de los TODO 3 y 4 no tenían ningún `assert`. Un 200, `modelo_cargado: true` y `3 passed` no dicen que la tarifa sea la correcta: el modelo estaba cargado, pero nadie lo usaba.

**Respuesta 2 (TODO 1):** con el esquema completo, ¿qué esperas que responda el servicio a un viaje sin `distancia_km`? ¿Y a uno sin `zona_origen`?

A un viaje sin `distancia_km`, 200 con una tarifa: en el esquema `distancia_km` es opcional (`float | None = None`) y el pipeline la imputa con la mediana; respondió 68.56 en vez de 70.39 para el viaje Midtown-JFK. A un viaje sin `zona_origen`, 422: es obligatoria en el esquema (sin la zona no se puede saber si es tarifa fija), y FastAPI lo rechaza con `"Field required"` en `body.zona_origen`.

**Respuesta 3 (TODO 2):** el modelo se entrenó con `hora_sin`, `hora_cos` y `es_hora_pico`, pero la app manda solo la fecha y hora. ¿Qué pasaría si el servicio calculara `es_hora_pico` con otras horas que las del entrenamiento?

El modelo recibiría una feature distinta de la que aprendió: un viaje de las 8:30 llegaría marcado como fuera de hora pico (o al revés), y el modelo aplicaría lo que aprendió para la otra franja, con una tarifa sesgada sin ningún error visible: el servicio respondería 200 igual. Es training-serving skew. Por eso el servicio importa `agregar_features` de `features_taxis.py`, la misma función con que se calcularon las features de entrenamiento, en vez de reescribir el cálculo.

**Respuesta 4 (TODO 3 y 4):** el código 422 del viaje sin zona de origen, ¿lo produce tu código o FastAPI? ¿La petición llega al modelo?

Lo produce FastAPI, no mi código: al validar el cuerpo contra el esquema `Viaje` de pydantic falta un campo obligatorio, y FastAPI responde 422 antes de llamar a la función `predecir`. La petición no llega al modelo.

**Respuesta 5 (TODO 5):** construye y corre la imagen con el `CMD` sin resolver (`docker build -t servicio-tarifa .` y `docker run -p 8000:8000 servicio-tarifa`). El log dice que uvicorn está corriendo, pero `curl localhost:8000/salud` falla. ¿Por qué?

Sin `--host 0.0.0.0`, uvicorn escucha en `127.0.0.1` dentro del contenedor: solo acepta conexiones que vienen del propio contenedor. `docker run -p 8000:8000` reenvía el puerto 8000 de la máquina a la interfaz de red del contenedor, no a su `localhost`, así que nadie atiende y `curl localhost:8000/salud` falla. El `CMD` resuelto es `["uvicorn", "servicio:app", "--host", "0.0.0.0", "--port", "8000"]`.

**Lo que respondió el servicio:**

Midtown → JFK Airport, 26.4 km, 2 pasajeros, tarjeta, 2026-11-05 08:30: `{"tarifa_estimada": 70.39}`. Sin `zona_origen`: código 422 y `{"detail": [{"type": "missing", "loc": ["body", "zona_origen"], "msg": "Field required", "input": {"fecha_hora_inicio": "2026-11-05 08:30", "zona_destino": "JFK Airport", "distancia_km": 26.4, "pasajeros": 2, "metodo_pago": "tarjeta"}}]}`. `pytest`: 3 passed.

## Durante el ConcepTest

**Tu voto, antes de discutir en pareja** (A, B, C o D):

Sin letra: las opciones se proyectaron en clase y no están en este README. En palabras: el servicio tiene que calcular las features con el mismo código del entrenamiento y rechazar las entradas inválidas antes del modelo.

**Tu razonamiento:**

Si el servicio calcula la hora pico con otras horas, responde 200 con una tarifa mala y nadie se entera. Importar la misma función evita esa diferencia. Y responder 200 no prueba nada: sin resolver el ejercicio, el servicio devolvía 0.0 para cualquier viaje y las tres pruebas pasaban.

**Después de discutir en pareja, ¿cambiaste de voto? ¿Por qué?**

No tengo anotada una discusión en pareja. Cambiaría de posición si el cálculo tuviera que vivir en otro lenguaje; ahí haría falta una prueba que compare los dos resultados con los mismos casos.

## Ejercicio 2: el fraude, en el momento del pago

Solo o en pareja. Carpeta: [`starter/ejercicio2/`](./starter/ejercicio2/). La sesión pasada, los pagos se revisaban al día siguiente. Ahora la empresa quiere decidir en el momento del cobro si un pago va a revisión. [`servicio_fraude.py`](./starter/ejercicio2/servicio_fraude.py) expone el mismo gradient boosting en `/evaluar_pago`, que devuelve la probabilidad de fraude y la decisión. Mismo esqueleto del Ejercicio 1: los pasos 1 a 3 tienen `TODO` (el esquema, la probabilidad y la prueba del pago válido); el paso 4 (la decisión con el umbral) y el paso 5 (la prueba del pago sin monto) solo tienen un comentario. El `Dockerfile` ya está completo. Primero `python entrenar_fraude.py`; después resuelve y corre `python comprobar.py` hasta que los cinco pasos digan `OK`.

**Respuesta 1:** levanta el servicio y evalúa dos pagos: uno de madrugada, por app, con tarjeta nueva, dos intentos fallidos y ningún viaje previo; otro de la tarde, con tarjeta conocida y 22 viajes previos. ¿Qué probabilidad y qué decisión recibió cada uno?

El de madrugada (02:40, app, tarjeta nueva, 2 intentos fallidos, 0 viajes previos, 41.30 dólares): `{"probabilidad_fraude": 0.9996, "revisar": true}`. El de la tarde (14:10, tarjeta conocida, 22 viajes previos, 19.80 dólares): `{"probabilidad_fraude": 0.0159, "revisar": false}`. `comprobar.py`: los cinco pasos OK.

**Respuesta 2:** el servicio devuelve la decisión (`revisar`) además de la probabilidad. ¿Qué gana la app con eso? ¿Qué tendría que cambiar si la empresa decide mañana que el umbral es 0.20?

La app no tiene que saber el umbral ni la regla de negocio: recibe una decisión que puede aplicar directo (mandar a revisión o no), y todas las aplicaciones que llamen al servicio deciden igual. Si mañana el umbral es 0.20, se cambia `UMBRAL` en `servicio_fraude.py`, se reconstruye la imagen y se vuelve a desplegar; la app no cambia. (Mejor aún sería leerlo de una variable de entorno o guardarlo junto a la versión del modelo, para cambiarlo sin tocar el código.)

**Respuesta 3:** el mismo pago, evaluado por este servicio y por el lote de la sesión pasada, ¿da la misma probabilidad? ¿Qué tiene que ser igual en los dos para que así sea?

Sí, si todo lo que interviene es igual: el mismo archivo de modelo (`modelo_fraude.joblib`, mismo entrenamiento), la misma preparación (`agregar_features` y `columnas` de `preparacion_pagos.py`, que importan los dos) y los mismos datos del pago, con la fecha interpretada igual (la hora sale de `fecha_hora`). La única diferencia esperable es el redondeo: el lote guarda 4 decimales y el servicio también.

**Si terminas antes:** manda a `/evaluar_pago` un pago con `"monto": "cuarenta"`. ¿Qué responde el servicio, y qué línea de `servicio_fraude.py` produce esa respuesta?

Responde 422 con `{"detail": [{"type": "float_parsing", "loc": ["body", "monto"], "msg": "Input should be a valid number, unable to parse string as a number", "input": "cuarenta"}]}`. No lo produce ninguna línea de la función: lo produce la declaración `monto: float` de la clase `Pago` (el esquema de pydantic), que FastAPI valida antes de llamar a `evaluar_pago`.

## Ejercicio 3: el servicio de tu proyecto

Usa tu proyecto en [`psets/proyecto/`](../../psets/README.md) y el modelo final que registraste en MLflow (Semana 11). Esta vez no hay plantilla. Aunque tu proyecto se despliegue por lotes, el servicio también se construye: es la forma en que otro sistema (tu propio lote, un tablero, otra aplicación) le pide una predicción a tu modelo.

### Entregable 1: el servicio, en `psets/proyecto/servicio/`

- Un script que exporte tu modelo final desde MLflow a `servicio/modelo.joblib` (`mlflow.sklearn.load_model("runs:/<run_id>/modelo")` y `joblib.dump`). El archivo no se sube: se regenera con ese script.
- `servicio/api.py`, con `/salud` y una ruta de predicción. El esquema de entrada recibe los datos como los conoce quien llama, y el servicio calcula las features con las mismas funciones de tu `modelado/pipeline_proyecto.py`, importadas desde ahí (`from modelado.pipeline_proyecto import ...`), no copiadas.
- `servicio/Dockerfile` y `servicio/requirements.txt`, con la misma versión de scikit-learn con que entrenaste. La imagen se construye desde `psets/proyecto/`, porque necesita `modelado/` además de `servicio/`: `docker build -f servicio/Dockerfile -t <tu-servicio> .`

El servicio corre desde `psets/proyecto/`: `uvicorn servicio.api:app --port 8000`. El archivo [`psets/proyecto/conftest.py`](../../psets/proyecto/conftest.py) hace que las pruebas también encuentren `modelado/` desde ahí.

### Entregable 2: `servicio/test_api.py`

Al menos tres pruebas con `TestClient`: `/salud`, una predicción válida con un modelo de prueba (no tu `modelo.joblib`, que no existe en GitHub Actions) y una entrada inválida que recibe 422. El workflow de la sesión pasada ya corre todo lo que hay en `psets/proyecto`: en tu próximo push, GitHub corre también estas pruebas.

### Entregable 3: respuestas

En `proyecto/README.md`, agrega la sección **Cómo correr el servicio**: cómo se exporta el modelo, cómo se construye y se levanta el contenedor, y un ejemplo de petición con su respuesta.

**¿Qué datos recibe tu servicio, y cuáles de tus features calcula él mismo? ¿Cómo sabes que las calcula igual que en el entrenamiento?**

Recibe lo que sabe quien pide la predicción al cerrar el día t: `cod_canton`, `cod_provincia`, `fecha` (t), `es_feriado_t3` y `conteos`, los 29 conteos diarios de emergencias del cantón de t-28 a t. El servicio calcula `n_emergencias`, `lag_1d`, `lag_4d`, `lag_7d`, `media_prev_7d`, `media_prev_28d` y `dia_semana_t3` con `features_de_historia` de `modelado/pipeline_proyecto.py`, que arma las filas y llama a la misma `agregar_features` del entrenamiento (los rezagos con `agregar_rezagos`). Lo sé por tres cosas: es la misma función, importada y no copiada; sobre la OBT, `agregar_rezagos` da los mismos valores que las columnas que trae la OBT (diferencia máxima 2·10⁻¹³) y el modelo reentrenado reproduce la AP de la Semana 11 (0.1408); y `test_features_de_historia_igual_que_entrenamiento` comprueba en cada push que la fila del servicio es igual a la del entrenamiento. Código: [`psets/proyecto/servicio/api.py`](../../psets/proyecto/servicio/api.py), pruebas en [`servicio/test_api.py`](../../psets/proyecto/servicio/test_api.py).

**Pega una petición a tu servicio corriendo en el contenedor, y su respuesta:**

Contenedor `docker run -p 8000:8000 ecu911-servicio` (construido con `docker build -f servicio/Dockerfile -t ecu911-servicio .` desde `psets/proyecto/`), Quito al cerrar el 20 de diciembre de 2025:

```
curl -X POST localhost:8000/predecir -H "Content-Type: application/json" -d '{"cod_canton": "1701", "cod_provincia": "17", "fecha": "2025-12-20", "es_feriado_t3": false, "conteos": [2484.0, 2211.0, 1591.0, 1724.0, 1925.0, 1914.0, 2141.0, 2360.0, 2331.0, 1824.0, 1730.0, 2006.0, 2365.0, 2626.0, 2686.0, 2309.0, 1670.0, 1681.0, 1626.0, 1872.0, 1979.0, 2414.0, 2350.0, 1694.0, 1782.0, 2003.0, 1957.0, 2336.0, 2725.0]}'
```

```json
{"id_prediccion": "6a137a2ce3e144a6a8d99f9575db67cc", "cod_canton": "1701", "fecha_objetivo": "2025-12-23", "probabilidad_alta_demanda": 0.0668, "alerta": false, "umbral": 0.1, "version_modelo": "1"}
```

Con 3 conteos en vez de 29, el contenedor responde 422: `"List should have at least 29 items after validation, not 3"`.

## Antes de la próxima sesión

**Lectura:** ["What Is Model Governance?"](https://www.ibm.com/think/topics/model-governance), IBM.

Tu servicio carga `modelo.joblib`, el archivo que exportaste hoy. Si la semana que viene reentrenas y vuelves a exportar, el archivo se reemplaza. Si mañana un usuario reclama por una predicción de hoy, ¿cómo sabrías qué modelo la produjo? ¿Y cómo volverías al modelo anterior si el nuevo resulta peor?

Con un solo archivo que se sobrescribe, no lo sabría: la predicción de hoy no guarda nada que identifique el modelo, y el archivo de hoy ya no existe la semana que viene. Haría falta que cada versión del modelo quede guardada con un identificador (un registro de modelos, como el de MLflow, con número de versión y la corrida que lo produjo), que cada predicción guarde ese identificador, y que el servicio cargue "la versión en producción" por un nombre que se pueda mover (un alias). Volver al modelo anterior sería mover el alias a la versión anterior y reiniciar o redesplegar, sin reentrenar.
