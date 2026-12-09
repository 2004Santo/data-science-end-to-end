# Despliegue del modelo: por lotes, con un servicio para quien lo necesite

Proyecto: alerta de alta demanda de emergencias del ECU 911 por cantón. Al cerrar el día t, el modelo estima la probabilidad de que el día t+3 supere el P90 de ese cantón para ese día de la semana (P90 calculado solo con el entrenamiento). Con probabilidad ≥ 0.1 (umbral elegido en validación temporal, Semana 11) se emite una alerta al responsable operativo del cantón, para revisión humana y posible refuerzo de turnos.

## Decisión: predicción por lotes, una vez al día

| Pregunta | Respuesta en este proyecto |
|---|---|
| Qué decisión habilita | Reforzar (o no) los turnos de despacho y de ambulancias del cantón para el día t+3. |
| Quién la usa | El responsable operativo del cantón / centro zonal del ECU 911, que arma los turnos con días de anticipación. |
| Cuánto puede esperar | **Horas.** La predicción de t+3 se necesita la mañana de t+1 para mover turnos con 2 días de margen. Que tarde 100 ms o 10 minutos no cambia nada; que llegue un día tarde sí (el turno ya está armado). |
| Cuántos casos y si se conocen | 10 cantones en la muestra (224 en la OBT completa): **una predicción por cantón y por día**, todos conocidos de antemano. 224 filas por día caben en un lote de segundos. |
| Qué datos necesitan las features | Los conteos diarios de emergencias de t-28 a t del cantón (para `n_emergencias`, `lag_1d`, `lag_4d`, `lag_7d`, `media_prev_7d`, `media_prev_28d`), el día de la semana de t+3 y si t+3 es feriado. Todo existe al cerrar el día t: viene de la tabla diaria del warehouse del PSet 2 y del calendario de feriados. Nada depende de algo que ocurra en el momento de la consulta. |
| Qué se pierde con el patrón descartado (en línea) | Nada que importe aquí: no hay un usuario esperando una respuesta ni casos nuevos que aparezcan durante el día. El patrón en línea costaría un servicio corriendo todo el día, monitoreo de latencia y disponibilidad, para responder preguntas que se pueden calcular de una sola vez. Lo que sí se pierde con el lote es reaccionar dentro del día (por ejemplo, si a media tarde de t ya hay el doble de llamadas): eso es otro problema (detección en tiempo real con el stream de llamadas), no el que resuelve este modelo. |

**Número que decide:** la alerta puede esperar **del orden de 12 horas** (del cierre de t a la mañana de t+1). Eso es un lote diario, no un servicio en línea.

Aun así, el modelo también está detrás de una API (`servicio/api.py`, Semana 12): es la forma en que el lote diario, un tablero u otra aplicación le piden una predicción, siempre con el mismo cálculo de features. El lote diario es un cliente más del servicio (`monitoreo/simular_produccion.py` hace exactamente eso con el período de prueba).

## El servicio (Semana 12)

- `servicio/api.py`: FastAPI con `/salud`, `/predecir`, `/metricas` y `/deriva`.
- La entrada es lo que conoce quien llama: `cod_canton`, `cod_provincia`, `fecha` (el día t), `es_feriado_t3` y `conteos` (29 conteos diarios, de t-28 a t). El servicio arma las features con `features_de_historia` de `modelado/pipeline_proyecto.py`, que usa la misma `agregar_features` del entrenamiento. Desde la Semana 12, `agregar_features` recalcula los rezagos y medias móviles con `agregar_rezagos` en vez de leerlos de la OBT: sobre la OBT da los mismos valores (diferencia máxima 2·10⁻¹³) y el modelo reentrenado reproduce la AP de la Semana 11 (0.1408). La prueba `test_features_de_historia_igual_que_entrenamiento` lo comprueba en cada push.
- Una entrada incompleta (menos de 29 conteos, conteos negativos, un código que no es DPA, una fecha inválida, un campo faltante) recibe 422 antes de llegar al modelo.
- `servicio/Dockerfile` construye la imagen desde `psets/proyecto/`, con `scikit-learn==1.5.2` (la versión con que se entrenó, `servicio/requirements.txt`).

## Versionado y registro (Semana 13)

| | |
|---|---|
| Nombre en el registro de MLflow | `ecu911-alta-demanda` (experimento `ecu911-alta-demanda-registro`) |
| Versiones | **1**: gradient boosting, `n_estimators=100`, `max_depth=3` (el modelo final de la Semana 11). **2**: `n_estimators=300`, `max_depth=2`. |
| En producción (`@produccion`) | **Versión 1**: AP 0.1408 y costo 56.70 por cada 100 cantón-días en la prueba temporal (julio de 2025 a agosto de 2026), contra 63.68 sin modelo. La versión 2 dio AP 0.1325 y costo 57.74. |
| Dónde queda la decisión | Cada versión lleva la etiqueta `umbral` (0.1) y la etiqueta `validacion` con el resultado y el motivo: la 1 "aprobada: menor costo por 100 en prueba temporal", la 2 "rechazada: costo 57.74 > 56.70 de la versión 1". La corrida de cada versión guarda las columnas, la fecha de corte, la huella de los datos y las métricas. |

**Criterio para mover el alias.** Una versión nueva pasa a `produccion` solo si, en la misma prueba temporal (mismo corte, misma huella de datos o una posterior documentada), tiene **menor costo por 100 cantón-días** que la versión en producción con el umbral 0.1, y su AP no es menor. Además pasa las pruebas (`pytest psets/proyecto`). Lo propone el equipo de datos; lo aprueba el responsable operativo que usa las alertas, porque cambia cuántas alertas recibe. La decisión queda en las etiquetas de la versión en MLflow y en el commit que actualiza este documento.

**Cómo sabe el servicio qué versión sirve.** `python -m servicio.exportar_modelo` exporta la versión con el alias `produccion` a `servicio/modelo.joblib` y escribe su número en `servicio/modelo_version.txt`. La imagen lleva los dos archivos: el contenedor no habla con MLflow. `/salud` y cada respuesta de `/predecir` devuelven `version_modelo`, y cada predicción queda en `monitoreo/predicciones.jsonl` con esa versión.

**Volver a la versión anterior** (por ejemplo, si una versión 3 resultara peor):

```
cd psets/proyecto
python -m servicio.promover 1                   # el alias vuelve a la versión 1
python -m servicio.exportar_modelo              # modelo.joblib y modelo_version.txt de la versión 1
docker build -f servicio/Dockerfile -t ecu911-servicio .
docker run -p 8000:8000 ecu911-servicio         # /salud dice version_modelo "1"
```

No hace falta reentrenar: la versión 1 sigue en el registro, con su corrida y su artefacto.
