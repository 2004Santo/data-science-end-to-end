# Semana 13, Sesión 1: Despliegue en producción: versionado y registro de modelos

> Objetivo de la sesión: versionar y registrar el modelo desplegado de tu proyecto, explicando qué problema resuelve un registro de modelos frente a sobrescribir el mismo archivo cada vez que se reentrena.

**Lectura previa de esta sesión:** ["What Is Model Governance?"](https://www.ibm.com/think/topics/model-governance), IBM.

**Referencia de esta sesión:** *Designing Machine Learning Systems*, Cap. 10: Infrastructure and Tooling for MLOps.

## Requisitos antes de esta sesión

Nada nuevo que instalar. El registro de modelos es parte del mismo servidor de MLflow que usas desde la Semana 11: se levanta solo al iniciar el Codespace, en el puerto 5050 (si no responde, `bash .devcontainer/mlflow-server.sh`). Los scripts lo encuentran por la variable `MLFLOW_TRACKING_URI`. Los laboratorios de hoy son scripts.

## Antes de empezar

A partir de la lectura previa:

**Según el artículo, ¿qué es la gobernanza de modelos, y qué componentes la forman?**

Es el marco de políticas, procesos, roles y herramientas con que una organización controla sus modelos durante todo su ciclo de vida (desarrollo, validación, despliegue, monitoreo y retiro), para que sean transparentes, auditables, confiables y cumplan las normas. Sus componentes: un inventario o registro central de modelos; documentación y trazabilidad (linaje de datos, código y parámetros, versiones); validación y pruebas antes de desplegar; control de acceso y responsables definidos (quién aprueba qué); monitoreo del desempeño, la deriva y el sesgo en producción; y registros de auditoría y cumplimiento regulatorio.

**El artículo pide un inventario central de modelos. ¿Qué datos tendría que tener ese inventario sobre cada modelo, y para qué los necesita alguien que no lo entrenó?**

De cada modelo: nombre y propósito (qué decisión apoya), responsable, versiones con su fecha, los datos con que se entrenó (fuente y versión), el código y los hiperparámetros, las métricas de validación con su esquema, qué versión está en producción y desde cuándo, quién aprobó cada cambio, sus limitaciones y riesgos conocidos, y su estado de monitoreo. Alguien que no lo entrenó lo necesita para responder un reclamo (qué modelo produjo esta predicción), auditarlo, reproducir su resultado, decidir si se puede usar para otra cosa, o volver a una versión anterior sin tener que preguntarle a quien lo hizo.

## Pregunta de apertura

La sesión pasada, tu servicio cargaba `modelo.joblib`. Si la semana que viene reentrenas y vuelves a exportar, el archivo se reemplaza. Si mañana un usuario reclama por una predicción de hoy, ¿cómo sabrías qué modelo la produjo? ¿Y cómo volverías al modelo anterior si el nuevo resulta peor?

Con el archivo que se sobrescribe, no lo sabría: la predicción de hoy no guarda qué modelo la produjo, y el archivo de hoy desaparece al exportar el siguiente. Tampoco podría volver al anterior sin reentrenarlo, si es que todavía tengo exactamente los mismos datos, código y semillas. Hace falta guardar cada versión con un número y la corrida que la produjo (un registro de modelos), que el servicio cargue la versión por un alias que se mueve ("produccion"), y que cada respuesta diga qué versión la calculó.

## Ejercicio 1: la tarifa, con registro

Carpeta: [`starter/ejercicio1/`](./starter/ejercicio1/). Es el servicio de la tarifa de la sesión pasada, ahora con el modelo en el registro de MLflow en vez de un archivo. [`registrar_modelo.py`](./starter/ejercicio1/registrar_modelo.py) entrena la red neuronal con el número de neuronas que le pases y la registra como una versión nueva del modelo `tarifa-taxis`. [`promover.py`](./starter/ejercicio1/promover.py) pone el alias `produccion` en la versión que le pases. [`versiones.py`](./starter/ejercicio1/versiones.py) lista las versiones con su error y sus alias (no lo modifiques). [`servicio.py`](./starter/ejercicio1/servicio.py) carga la versión que tiene el alias `produccion`. Los 4 `TODO`: registrar, promover, cargar desde el registro y responder qué versión calculó cada tarifa.

Desde la carpeta del ejercicio, corre todo una vez antes de tocar nada:

```
python registrar_modelo.py 64
python versiones.py
python promover.py 1
pytest -v
```

**Respuesta 1 (antes de los TODO):** `registrar_modelo.py` dice `Version None`, `versiones.py` no imprime nada y `promover.py` termina con un error. ¿Qué dice el error, y qué te dice sobre lo que hay en el registro?

`promover.py` termina con `RESOURCE_DOES_NOT_EXIST: Registered Model with name=tarifa-taxis not found` al buscar el alias. Dice que en el registro no hay ningún modelo con ese nombre: `registrar_modelo.py` sí entrenó y guardó la corrida en el experimento, pero sin `registered_model_name` no creó ninguna versión (por eso `Version None` y `versiones.py` vacío). Una corrida con su modelo no es lo mismo que una versión registrada.

**Respuesta 2 (TODO 1):** registra dos versiones, una con 64 neuronas y otra con 8. Antes de correr `versiones.py`, ¿cuántas versiones esperas ver, y qué pasó con la primera cuando registraste la segunda?

Dos versiones: la 1 (64 neuronas, MAE 1.1695) y la 2 (8 neuronas, MAE 1.1877). A la primera no le pasó nada: registrar la segunda agrega una versión nueva y la 1 sigue ahí, con su corrida y su artefacto. Ninguna tiene alias todavía.

**Respuesta 3 (TODO 2 y 3):** pon `produccion` en la versión 2 y levanta el servicio (`uvicorn servicio:app --port 8000`). ¿Qué versión dice `/salud`? Ahora mueve el alias a la versión 1 sin reiniciar uvicorn: ¿qué versión responde el servicio? ¿Y después de reiniciarlo?

Con `produccion` en la versión 2, `/salud` dijo `{"estado": "ok", "modelo_cargado": true, "version_modelo": "2"}`. Al mover el alias a la versión 1 sin reiniciar, el servicio siguió respondiendo con la 2 (`{"tarifa_estimada": 69.98, "version_modelo": "2"}`): lee el alias una sola vez, al arrancar. Después de reiniciar uvicorn respondió con la 1 (`{"tarifa_estimada": 70.07, "version_modelo": "1"}`). Mover el alias no cambia nada hasta que el servicio vuelve a cargar el modelo.

**Respuesta 4 (TODO 4):** las pruebas usan un modelo de prueba y una versión inventada, `"7"`, sin servidor de MLflow. ¿Qué prueba falla antes del `TODO 4`, y qué comprueba que el `/salud` no comprobaba?

Falla `test_cada_prediccion_dice_que_version_la_calculo`: la respuesta era `{"tarifa_estimada": 20.0}`, sin `version_modelo`, y la prueba espera `{"tarifa_estimada": 20.0, "version_modelo": "7"}`. `/salud` solo dice qué versión cargó el servicio ahora; la prueba comprueba que cada predicción lleva la versión que la calculó, que es lo que sirve cuando alguien reclama por una tarifa de ayer y el alias ya se movió.

**Lo que respondió el servicio:**

Viaje Midtown → JFK Airport (2026-11-05 08:30, 26.4 km, 2 pasajeros, tarjeta): con la versión 2 (8 neuronas), `{"tarifa_estimada": 69.98, "version_modelo": "2"}`; con la versión 1 (64 neuronas), después de mover el alias y reiniciar, `{"tarifa_estimada": 70.07, "version_modelo": "1"}`. Al final dejé `produccion` en la versión 2. `pytest`: 2 passed.

## Durante el ConcepTest

**Tu voto, antes de discutir en pareja** (A, B, C o D):

Sin letra: las opciones se proyectaron en clase y no están en este README. En palabras: registrar una versión no es ponerla en producción; producción es un alias que se mueve, y cada predicción debe decir qué versión la calculó.

**Tu razonamiento:**

Al mover el alias de la versión 2 a la 1, el servicio siguió respondiendo con la 2 hasta que lo reinicié. Si solo se mira el registro, se creería que ya cambió. Con `version_modelo` en la respuesta se sabe qué modelo produjo cada tarifa, y volver atrás es mover el alias, no reentrenar.

**Después de discutir en pareja, ¿cambiaste de voto? ¿Por qué?**

No tengo anotada una discusión en pareja. Cambiaría de posición si el servicio consultara el alias en cada petición: el cambio sería inmediato, a cambio de depender del registro para responder.

## Ejercicio 2: el ciclo de vida del modelo de fraude

Solo o en pareja. Carpeta: [`starter/ejercicio2/`](./starter/ejercicio2/). El equipo de fraude entrena modelos candidatos cada tanto, y quiere una regla: una versión llega a `produccion` solo si detecta más fraudes (mayor recall al umbral de 0.10) que la que está ahí. [`ciclo_fraude.py`](./starter/ejercicio2/ciclo_fraude.py) entrena tres candidatos, registra cada uno y decide si lo promueve. Los pasos 1 a 3 tienen `TODO`: registrar una versión con sus métricas, leer la métrica de una versión y averiguar qué versión está en producción. Los pasos 4 (decidir y mover el alias) y 5 (etiquetar la versión con el resultado) solo tienen un comentario. Resuelve y corre `python comprobar.py` hasta que los cinco pasos digan `OK`; después, `python ciclo_fraude.py`.

**Respuesta 1:** ¿qué versión quedó en producción, y por qué no la última que se registró?

Quedó la versión 2 (gradient boosting, recall 0.661 y precision 0.429 al umbral 0.10). La última registrada fue la 3 (logística muy regularizada), pero su recall (0.102) es mucho menor que el de la 2, y la regla solo promueve si el recall mejora. La 1 (logística, recall 0.644) se promovió primero porque no había ninguna en producción, y la 2 la reemplazó porque detecta más fraudes.

**Respuesta 2:** la regresión logística muy regularizada tiene la mayor precisión de las tres. ¿Por qué la regla la rechazó? ¿Qué tendría que cambiar en la regla si la empresa decide que las falsas alarmas cuestan más que los fraudes no detectados?

Porque la regla compara solo el recall: con 0.102 detecta 1 de cada 10 fraudes, contra 0.661 de la versión 2, aunque su precision (0.667) sea la mayor (marca pocos pagos, pero casi todos son fraude). Si las falsas alarmas costaran más que los fraudes no detectados, la regla tendría que comparar el costo total al umbral (fraudes no detectados por su costo + falsas alarmas por el suyo), o exigir una precision mínima, en vez del recall solo; y el umbral mismo habría que recalcularlo con los costos nuevos.

**Respuesta 3:** abre el modelo `fraude-pagos` en la interfaz de MLflow (puerto 5050, pestaña **Models**). Si dentro de un mes alguien pregunta por qué la versión 3 nunca llegó a producción, ¿dónde está la respuesta?

En el registro de MLflow, en la versión 3 de `fraude-pagos`: sus etiquetas `validacion = rechazada` y `comparada_con = 2` dicen que perdió contra la versión 2, y su corrida (`logistica-muy-regularizada`) guarda el recall (0.102) y la precision (0.667) con que se comparó; la corrida de la versión 2 guarda su recall (0.661). No depende de que alguien lo recuerde.

**Si terminas antes:** vuelve a correr `python ciclo_fraude.py`. ¿Cuántas versiones hay ahora, y cuál está en producción? ¿Es lo que esperabas?

Hay 6 versiones, y la 2 sigue en producción. Lo esperaba: los tres candidatos se entrenan igual (misma división, misma semilla), así que las versiones 4, 5 y 6 repiten las métricas de la 1, 2 y 3 y ninguna tiene recall estrictamente mayor que 0.661; las tres quedaron `rechazada`, comparadas con la 2. Volver a correr no reemplaza nada: agrega versiones.

## Ejercicio 3: el registro de tu proyecto

Usa tu proyecto en [`psets/proyecto/`](../../psets/README.md) y el servicio que construiste la sesión pasada. Esta vez no hay plantilla.

### Entregable 1: el modelo, en el registro

- `servicio/registrar_modelo.py`: entrena tu modelo final, guarda su métrica principal en la corrida y lo registra como una versión nueva de un modelo con el nombre de tu proyecto. Cada vez que lo corres crea una versión; ninguna reemplaza a otra.
- `servicio/promover.py`: pone el alias `produccion` en la versión que le pases.
- Al menos dos versiones registradas (por ejemplo, con dos valores de un hiperparámetro), y una de ellas con el alias `produccion`.

Corre los scripts desde `psets/proyecto/` como módulos (`python -m servicio.registrar_modelo`), para que encuentren `modelado/`.

### Entregable 2: el servicio sabe qué versión sirve

- El script que exportaba el modelo (Semana 12) ahora exporta la versión con el alias `produccion`, y guarda su número junto al modelo (por ejemplo, en `servicio/modelo_version.txt`). La imagen lleva los dos archivos adentro: el contenedor no necesita llegar al servidor de MLflow.
- `/salud` y cada predicción responden `version_modelo`.
- Una prueba en `servicio/test_api.py` que compruebe que la predicción incluye la versión, con un modelo de prueba y una versión inventada.

### Entregable 3: `docs/despliegue.md`

Agrega la sección **Versionado y registro**: cómo se llama tu modelo en el registro, qué versión está en producción y con qué métrica, con qué criterio se mueve el alias, y los pasos para volver a la versión anterior.

**¿Con qué criterio decides que una versión nueva de tu modelo pasa a producción? ¿Quién lo decide en tu proyecto, y dónde queda registrada la decisión?**

Una versión nueva pasa a `produccion` si, en la misma prueba temporal (desde julio de 2025), tiene menor costo por 100 cantón-días que la versión en producción con el umbral 0.1, y su AP no es menor, y pasa `pytest psets/proyecto`. Hoy: la versión 1 (gradient boosting de 100 árboles, AP 0.1408, costo 56.70, contra 63.68 sin modelo) está en producción; la versión 2 (300 árboles de profundidad 2: AP 0.1325, costo 57.74) quedó rechazada. Lo propone el equipo de datos y lo aprueba el responsable operativo que recibe las alertas. La decisión queda en las etiquetas `validacion` de cada versión en MLflow y en [`psets/proyecto/docs/despliegue.md`](../../psets/proyecto/docs/despliegue.md) (sección **Versionado y registro**). Scripts: `servicio/registrar_modelo.py`, `servicio/promover.py` y `servicio/exportar_modelo.py`.

**Si tu servicio corre en un contenedor sin acceso al servidor de MLflow, ¿cómo sabe qué versión está sirviendo?**

Porque la versión viaja dentro de la imagen: `python -m servicio.exportar_modelo` busca la versión con el alias `produccion`, guarda el modelo en `servicio/modelo.joblib` y su número en `servicio/modelo_version.txt`, y el `Dockerfile` copia los dos archivos. Al arrancar, el servicio lee ese número y lo devuelve en `/salud` y en cada predicción (`"version_modelo": "1"`), y lo guarda en el registro de predicciones. La prueba `test_prediccion_incluye_la_version` lo comprueba con una versión inventada ("7").

## Antes de la próxima sesión

**Lectura:** ["Machine learning model monitoring: Best practices"](https://www.datadoghq.com/blog/ml-model-monitoring-in-production-best-practices/), Datadog.

Tu servicio responde en unos milisegundos, `/salud` dice que todo está bien, y cada tarifa dice qué versión la calculó. ¿Qué le pasa a un modelo que responde rápido pero cada vez peor? ¿Cómo te enterarías?

Responde rápido y sin errores, así que ninguna métrica del sistema (latencia, códigos, `/salud`) cambia: el problema no se ve en el servicio. Me enteraría midiendo el desempeño del modelo con la verdad: guardando cada predicción con su identificador y su versión, y uniéndola después con la tarifa que realmente se cobró, para calcular el error por semana y compararlo con el de prueba. Mientras la verdad no llega, mirando si cambia la distribución de lo que llega o de lo que predice.
