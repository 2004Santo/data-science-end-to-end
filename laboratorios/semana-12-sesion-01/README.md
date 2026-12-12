# Semana 12, Sesión 1: Patrones de despliegue: ¿batch u online?

> Objetivo de la sesión: elegir entre servir el modelo de tu proyecto en modalidad batch o en modalidad online, justificando la decisión según la latencia que exige el caso de uso propuesto, y proteger con pruebas automáticas, que corren en cada cambio, el código que lo sirve.

**Lectura previa de esta sesión:** ["MLOps: Batch vs Online ML Systems"](https://medium.com/mlops-republic/mlops-batch-vs-online-ml-system-cbacee834837), MLOps Republic.

**Referencia de esta sesión:** *Designing Machine Learning Systems*, Chip Huyen, capítulo 7 (despliegue de modelos y servicio de predicción).

## Requisitos antes de esta sesión

Hoy se agregan tres herramientas: joblib (guardar un modelo entrenado en un archivo), pytest (pruebas automáticas) y GitHub Actions (integración continua). Las librerías nuevas ya están en `requirements.txt`, junto con FastAPI para la sesión siguiente. Sincroniza tu fork y reconstruye el contenedor ("Rebuild Container"), como en la Semana 11. Comprueba desde una terminal:

```
bash .devcontainer/verificar.sh
```

Debe mostrar `pytest 8.3.3` y `fastapi 0.115.4`.

Los laboratorios de hoy son scripts, no notebooks: lo que producen corre sin nadie mirando. Cada ejercicio entrena primero su modelo con un script que ya viene completo (`entrenar.py`), que lo guarda en un archivo `.joblib` dentro de la carpeta del ejercicio. Ese archivo no se sube al repositorio (`*.joblib` está en `.gitignore`).

## Antes de empezar

A partir de la lectura previa:

**Según el artículo, ¿qué distingue un sistema de predicción batch de uno online? Da un ejemplo de cada uno.**

Un sistema batch calcula las predicciones de una vez, periódicamente (cada noche, cada hora), para un conjunto de casos conocido, y las guarda en una tabla de donde la aplicación las lee cuando las necesita. Uno online calcula la predicción en el momento en que llega la petición, con los datos de ese momento, y la devuelve en milisegundos. Ejemplo batch: las recomendaciones de productos o el puntaje de abandono de cada cliente, recalculados cada noche. Ejemplo online: decidir si una transacción con tarjeta es fraude mientras se está cobrando, o estimar la tarifa de un viaje cuando el pasajero elige el destino.

**¿Qué limitación tiene el sistema batch que el online resuelve, y qué cuesta resolverla?**

El batch solo sirve para los casos que existían cuando corrió el lote y con los datos de ese momento: no puede responder por un caso nuevo (un usuario que acaba de registrarse, un destino que nadie reservó) ni usar lo que pasó después del lote, y gasta cómputo prediciendo casos que nadie va a consultar. El online lo resuelve, pero cuesta: un servicio siempre levantado y con baja latencia, features que estén disponibles en el momento de la petición (a veces un pipeline de streaming), escalar con el tráfico y vigilar latencia y disponibilidad además del modelo.

## Pregunta de apertura

La app de taxis usa dos modelos: uno estima la tarifa antes de pedir el viaje, otro decide si un pago es fraude. ¿Alguno de los dos se podría calcular una vez por noche para todos los casos posibles? ¿Cuál tiene que responder en el momento, y en cuánto tiempo?

La tarifa de un viaje reservado para mañana sí se puede calcular de noche: el viaje se conoce de antemano (los viajes programados). La tarifa de un viaje que se pide ahora, no: el destino lo escribe el pasajero en el momento y tiene que ver el precio en uno o dos segundos. El fraude tiene que responder en el momento del cobro, antes de que el pago se apruebe: en menos de lo que tarda el cobro (cientos de milisegundos). Calcularlo de noche para todos los casos posibles no tiene sentido: cada pago es nuevo y sus datos (monto, intentos fallidos, tarjeta nueva) solo existen cuando ocurre.

## Ejercicio 1: la tarifa de los viajes programados, por lotes

Carpeta: [`starter/ejercicio1/`](./starter/ejercicio1/). La app permite reservar un viaje para el día siguiente. Cada noche, [`predecir_lote.py`](./starter/ejercicio1/predecir_lote.py) estima la tarifa de los 60 viajes reservados en [`viajes_programados.csv`](./starter/ejercicio1/viajes_programados.csv) con la red neuronal que elegiste en la Semana 11, y deja las estimaciones en una tabla que la app lee por la mañana. [`test_predecir_lote.py`](./starter/ejercicio1/test_predecir_lote.py) tiene sus pruebas. Los 5 `TODO`: cargar el modelo, estimar, armar la tabla de salida y dos pruebas.

Desde la carpeta del ejercicio, corre todo una vez antes de tocar nada:

```
python entrenar.py
python predecir_lote.py
pytest -v
```

**Respuesta 1 (antes de los TODO):** sin resolver, `predecir_lote.py` escribe una tabla con una sola columna, y `pytest` dice `1 failed, 2 passed`. ¿Cómo pueden pasar dos pruebas si el script no estima ninguna tarifa?

Pasan las dos pruebas de los TODO 4 y 5 (`test_una_prediccion_por_viaje` y `test_viaje_incompleto_tambien_se_estima`) porque todavía no tienen ningún `assert`: llaman a `predecir_lote` y, como no lanza una excepción, pytest las marca como pasadas. Solo `test_columnas_de_salida` tiene un `assert` (las tres columnas), y esa es la que falla. Que una prueba pase no dice que el código funcione: dice que cumple lo que la prueba revisa, y esas dos no revisaban nada.

**Respuesta 2 (TODO 1 y 2):** 4 de los 60 viajes no tienen pasajeros y 2 no tienen método de pago. ¿Esperas que el script falle en esos viajes, que los salte, o que les estime una tarifa? ¿Por qué?

Que les estime una tarifa. El pipeline del modelo tiene imputadores (mediana para `pasajeros`, la categoría más frecuente para `metodo_pago`), así que esos viajes no rompen nada, y la tarifa casi no depende de esos dos datos (depende de la distancia y las zonas). Saltarlos dejaría a esos pasajeros sin precio en la app por un dato que no importa; fallar dejaría a los 60 sin precio. Así fue: los 4 viajes sin pasajeros recibieron 33.94, 29.88, 25.80 y 17.58 dólares, y los 2 sin método de pago 60.79 y 29.59.

**Respuesta 3 (TODO 3):** todas las filas de la tabla llevan la misma `version_modelo`. ¿Para qué guardarla en cada fila?

Para saber qué modelo produjo cada tarifa cuando la tabla se lea después: si un pasajero reclama, si se reentrena el modelo, o si conviven tablas de noches distintas, cada fila dice con qué versión exacta (la huella MD5 del archivo del modelo) se calculó. Si la versión estuviera solo en un log aparte, al unir o copiar la tabla se perdería.

**Respuesta 4 (TODO 4 y 5):** antes de escribir las dos pruebas, ¿qué cambio en `predecir_lote.py` haría fallar la del `TODO 4`? ¿Y la del `TODO 5`?

La del TODO 4 (una predicción por viaje, mismos `id_viaje` en el mismo orden) fallaría si `predecir_lote.py` descartara viajes (por ejemplo, un `dropna()` antes de predecir) o los reordenara. La del TODO 5 (el viaje incompleto también se estima) fallaría si se sacaran los imputadores del pipeline o si el script devolviera `NaN` en la tarifa de los viajes sin pasajeros en vez de estimarla.

**Lo que mostró el lote:**

Versión del modelo `f439d30fa0cd` (huella MD5 de `modelo_tarifa.joblib`). Tarifa más baja 4.67 dólares, más alta 70.26 (un viaje de tarifa fija al aeropuerto). Los 4 viajes sin pasajeros recibieron 33.94 (90023), 29.88 (90024), 25.80 (90025) y 17.58 (90048) dólares; los 2 sin método de pago, 60.79 (90044) y 29.59 (90050). `pytest`: 3 passed.

## Durante el ConcepTest

**Tu voto, antes de discutir en pareja** (A, B, C o D):

Sin letra: las opciones se proyectaron en clase y no están en este README. En palabras: lote o en línea se decide por cuánto puede esperar la decisión y si los casos se conocen de antemano, no por cuál es más moderno.

**Tu razonamiento:**

Los 60 viajes reservados se conocen la noche anterior, así que basta con estimarlos una vez y dejar la tabla lista. Es más simple, se puede revisar antes de publicar y, si falla, se vuelve a correr. Mi proyecto es igual: una alerta por cantón al día, con horas de margen.

**Después de discutir en pareja, ¿cambiaste de voto? ¿Por qué?**

No tengo anotada una discusión en pareja. Cambiaría de posición si el pasajero pidiera el viaje en el momento: ese caso no existe la noche anterior y necesita una respuesta en línea.

## Ejercicio 2: la cola de revisión de fraude

Solo o en pareja. Carpeta: [`starter/ejercicio2/`](./starter/ejercicio2/). Cada madrugada, [`puntuar_pagos.py`](./starter/ejercicio2/puntuar_pagos.py) calcula la probabilidad de fraude de los 300 pagos de ayer ([`pagos_ayer.csv`](./starter/ejercicio2/pagos_ayer.csv)) con el gradient boosting de la Semana 11, y arma la cola de revisión manual con los pagos que alcanzan el umbral de 0.10 que elegiste ese día. Mismo esqueleto del Ejercicio 1: los pasos 1 a 3 tienen `TODO`; el paso 4 (la cola) y el paso 5 (las pruebas de [`test_puntuar_pagos.py`](./starter/ejercicio2/test_puntuar_pagos.py)) solo tienen un comentario que dice qué hacer. Primero `python entrenar_fraude.py`; después resuelve y corre `python comprobar.py` hasta que los cinco pasos digan `OK`.

**Respuesta 1:** ¿cuántos pagos quedaron en la cola de revisión? ¿Cuántos fraudes esperarías encontrar en los 300 pagos, si la proporción es la de la Semana 11?

26 pagos quedaron en la cola de revisión (umbral 0.10), encabezados por 70058 (0.9984), 70222 (0.9952) y 70063 (0.9849). En la Semana 11 el 4.92% de los pagos era fraude (295 de 6000): en 300 pagos esperaría unos 15 fraudes. La cola tiene 26 porque con el umbral 0.10 se aceptan falsas alarmas a cambio de no dejar pasar fraudes (cada fraude no detectado cuesta 40 y cada revisión 3).

**Respuesta 2:** este modelo corre por lotes, una vez al día. ¿Qué pierde la empresa por no evaluar cada pago en el momento en que ocurre? ¿Qué tendría que pasar con la revisión para que eso importe?

Pierde la posibilidad de frenar el pago: cuando el lote corre de madrugada, el viaje ya terminó y el cobro ya se hizo, así que la revisión solo puede intentar recuperar el dinero o bloquear la tarjeta para la próxima vez. Mientras tanto, la misma tarjeta robada puede seguir pagando viajes todo el día. Importaría si la revisión pudiera actuar antes del cobro (retener el pago, pedir otra forma de pago, verificar al cliente) o si los fraudes vinieran en ráfagas de muchos pagos seguidos con la misma tarjeta: ahí cada hora de demora son más pagos perdidos.

**Respuesta 3:** la prueba de la cola de revisión arma su propia tabla de cuatro pagos con probabilidades escritas a mano, en vez de usar el modelo. ¿Qué gana la prueba con eso?

La prueba sabe exactamente qué resultado esperar (los pagos 4, 2 y 3, en ese orden) sin depender del modelo, de su entrenamiento ni de `pagos_ayer.csv`: prueba solo la lógica de la cola (filtrar por el umbral incluido el límite y ordenar). Si falla, el error está en `a_revisar`, no en el modelo. Además corre en cualquier máquina, también en GitHub Actions donde no existe `modelo_fraude.joblib`, y en milisegundos.

**Si terminas antes:** sube `UMBRAL` a 0.50 y vuelve a correr `puntuar_pagos.py`. ¿Cuántos pagos quedan en la cola? ¿Siguen pasando todas las pruebas? ¿Por qué?

Con `UMBRAL = 0.50` quedan 13 pagos en la cola (la mitad que con 0.10). Las pruebas siguen pasando (4 passed), porque `test_cola_de_revision` llama a `a_revisar` con su propio umbral de 0.10 y su propia tabla, sin usar la constante `UMBRAL`; y las demás pruebas no miran la cola. Las pruebas revisan el código, no el valor de negocio elegido.

## Ejercicio 3: el despliegue y las pruebas de tu proyecto

Usa tu proyecto en [`psets/proyecto/`](../../psets/README.md). Esta vez no hay plantilla.

### Entregable 1: `docs/despliegue.md`

Una página que diga si tu modelo se sirve por lotes o en línea, y por qué:

- Qué decisión habilita la predicción, quién la usa y cuánto tiempo puede esperar por ella (un número: milisegundos, horas, un día).
- Cuántos casos distintos hay que predecir, y si se conocen de antemano.
- Qué datos necesitan tus features en el momento de predecir, y si están disponibles en ese momento.
- Qué se pierde con el patrón que descartas.

### Entregable 2: las primeras pruebas de tu proyecto

Un archivo `psets/proyecto/modelado/test_pipeline_proyecto.py` con al menos tres pruebas sobre tu `pipeline_proyecto.py`, cada una con al menos un `assert`. Las pruebas arman sus propios datos (un `DataFrame` de pocas filas escrito a mano), no leen tu archivo de `data/`: en GitHub Actions ese archivo no existe. Ideas de qué probar: que la columna objetivo no está entre las que recibe el modelo; que una feature calculada da el valor que sabes calcular a mano; que una feature que mira hacia atrás en el tiempo no usa una fila del futuro; que la preparación acepta una categoría que no vio al entrenar.

Comprueba desde la raíz de tu fork que pasan, con el mismo comando que va a usar GitHub:

```
pytest psets/proyecto -v
```

### Entregable 3: la integración continua de tu fork

El archivo [`.github/workflows/pruebas.yml`](../../.github/workflows/pruebas.yml) le pide a GitHub que, en cada push, cree una máquina limpia, instale `requirements.txt` y corra `pytest psets/proyecto`. En tu fork viene apagado: en la página de tu fork, pestaña **Actions**, presiona "I understand my workflows, go ahead and enable them". Haz push de tus pruebas y espera la marca verde junto a tu commit.

**Pega el enlace a la ejecución de GitHub Actions donde pasan tus pruebas:**

https://github.com/2004Santo/data-science-end-to-end/actions/runs/48432874665 (commit `0ec7283`, workflow `pruebas`: `23 passed in 2.49s`, las 10 de `modelado/test_pipeline_proyecto.py` y las 13 de `servicio/test_api.py`).

**¿Qué patrón elegiste para tu proyecto, y qué número de latencia lo decide?**

Por lotes, una vez al día. El modelo predice si el día t+3 supera el P90 del cantón; el responsable operativo lo necesita la mañana de t+1 para mover turnos, así que la predicción puede esperar del orden de **12 horas** (del cierre de t a la mañana siguiente). Hay una predicción por cantón y por día, todas conocidas de antemano (10 en la muestra, 224 en la OBT completa), y las features (conteos de t-28 a t, día de la semana y feriado de t+3) existen al cerrar el día. Detalle en [`psets/proyecto/docs/despliegue.md`](../../psets/proyecto/docs/despliegue.md); las pruebas, en [`psets/proyecto/modelado/test_pipeline_proyecto.py`](../../psets/proyecto/modelado/test_pipeline_proyecto.py) (10 pruebas).

**Rompe a propósito una de tus pruebas (cambia un valor esperado), haz push y mira qué pasa en GitHub. Después arréglala. ¿Qué te dijo GitHub, y dónde lo viste?**

Cambié en `test_rezagos_calculados_a_mano` el valor esperado de `lag_1d` de 29 a 30 y lo subí (commit `234975e`). GitHub corrió el workflow en una máquina limpia y el commit quedó con una X roja: [ejecución 48433156730](https://github.com/2004Santo/data-science-end-to-end/actions/runs/48433156730), `FAILED psets/proyecto/modelado/test_pipeline_proyecto.py::test_rezagos_calculados_a_mano - assert 29.0 == 30` y `1 failed, 22 passed`; el paso termina con código distinto de 0 y GitHub marca la ejecución como fallida (y avisa por correo). Lo que dice la marca roja: que el commit rompe algo que antes funcionaba, sin que nadie tenga que correr las pruebas a mano; en un pull request, esa X se ve antes de unir el cambio a `master`. Volví a poner 29 y el commit siguiente quedó en verde.

## Antes de la próxima sesión

**Lectura:** ["Journey to Full-Stack Data Scientist: Model Deployment"](https://towardsdatascience.com/journey-to-full-stack-data-scientist-model-deployment-f385f244ec67/), Towards Data Science.

Hoy la app lee las tarifas de una tabla calculada de noche. Pero cuando un pasajero escribe un destino que no estaba reservado, no hay ninguna fila que leer. ¿Qué tendría que existir para que la app le pregunte al modelo en ese momento, y qué le mandaría?

Un servicio de predicción en línea: el modelo cargado detrás de una API (por ejemplo, FastAPI con una ruta `/predecir`) que reciba el viaje en el momento, como JSON, y devuelva la tarifa en la misma respuesta. La app le mandaría lo que sabe antes del viaje: fecha y hora de inicio, zona de origen y de destino, distancia estimada, pasajeros y método de pago. El servicio tendría que calcular las mismas features del entrenamiento (`hora_sin`, `hora_cos`, `es_hora_pico`, tarifa fija, fin de semana) a partir de esos datos.
