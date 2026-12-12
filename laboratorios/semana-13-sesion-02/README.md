# Semana 13, Sesión 2: Monitoreo en producción I: métricas de rendimiento

> Objetivo de la sesión: definir las métricas de monitoreo del modelo de tu proyecto en producción, distinguiendo métricas de sistema (latencia, disponibilidad) de métricas de modelo (desempeño).

**Lectura previa de esta sesión:** ["Machine learning model monitoring: Best practices"](https://www.datadoghq.com/blog/ml-model-monitoring-in-production-best-practices/), Datadog.

**Referencia de esta sesión:** *Designing Machine Learning Systems*, Cap. 8: Data Distribution Shifts and Monitoring.

## Requisitos antes de esta sesión

Nada nuevo que instalar. Los laboratorios de hoy son scripts. El Ejercicio 1 no necesita levantar uvicorn: `simular_noviembre.py` le manda las peticiones al servicio con `TestClient`, como las pruebas.

## Antes de empezar

A partir de la lectura previa:

**Según el artículo, ¿por qué no alcanza con vigilar la salud y el volumen de peticiones del servicio? ¿Qué hay que medir además?**

Porque un modelo puede fallar en silencio: el servicio sigue sano, responde rápido y con el volumen de siempre, pero sus predicciones empeoran (los datos que llegan cambiaron, la relación con lo que se predice cambió, o llega un dato mal formado que el modelo procesa igual). La salud y el volumen solo dicen que el servicio responde, no que responde bien. Además hay que medir el desempeño del modelo contra la verdad (accuracy, error, precision/recall según el caso), la calidad de los datos de entrada (nulos, rangos, tipos), y la deriva de las features y de las predicciones respecto del entrenamiento.

**El artículo dice que la verdad (ground truth) a veces llega con demora, o no llega. ¿Qué propone medir mientras tanto?**

Mientras la verdad no llega, propone vigilar lo que sí se conoce en el momento: la deriva de las entradas (que la distribución de las features se aleje de la de entrenamiento), la deriva de las predicciones (que cambie la distribución de lo que el modelo responde, por ejemplo la proporción de casos que marca) y la calidad de los datos. Son señales indirectas: avisan que algo cambió, no que el modelo se equivoque.

## Pregunta de apertura

Tu servicio responde en unos milisegundos, `/salud` dice que todo está bien, y cada tarifa dice qué versión la calculó. ¿Qué le pasa a un modelo que responde rápido pero cada vez peor? ¿Cómo te enterarías?

Que se equivoca cada vez más sin que nada en el servicio lo muestre: la latencia, los códigos 200 y `/salud` siguen iguales, y la tarifa trae su versión. Me enteraría solo comparando cada tarifa estimada con la que se cobró al terminar el viaje: guardando cada predicción con un identificador, uniéndola después con el cobro y calculando el error por semana, para ver si se aleja del MAE de prueba (1.17).

## Ejercicio 1: la tarifa, instrumentada

Carpeta: [`starter/ejercicio1/`](./starter/ejercicio1/). Es el servicio de la tarifa con la versión 1 del modelo (la red de 64 neuronas), ahora con dos agregados. Un middleware (una función que corre alrededor de cada petición) mide cuánto tarda cada predicción y con qué código responde; `/metricas` resume esas mediciones. Y cada predicción queda guardada en `predicciones.jsonl`, con un identificador que la app guarda junto al viaje. [`simular_noviembre.py`](./starter/ejercicio1/simular_noviembre.py) manda al servicio los 1156 viajes de noviembre y escribe `cobros.csv`, lo que el sistema de cobros anotó al terminar cada viaje: el identificador de la predicción y la tarifa cobrada (no lo modifiques). [`desempeno.py`](./starter/ejercicio1/desempeno.py) une las dos cosas y calcula el error por semana. Los 4 `TODO`: medir la latencia, resumir las métricas, guardar cada predicción y calcular el error por semana.

Desde la carpeta del ejercicio, corre todo una vez antes de tocar nada:

```
python entrenar.py
python simular_noviembre.py
python desempeno.py
pytest -v
```

**Respuesta 1 (antes de los TODO):** los 1156 viajes recibieron su tarifa. ¿Qué dicen `/metricas` y `desempeno.py`? ¿Qué podrías afirmar sobre el servicio en noviembre?

`/metricas` respondía `{}` (vacío: el middleware no medía nada y el resumen no calculaba nada) y `desempeno.py` terminaba con `No hay predicciones.jsonl: el servicio no esta guardando sus predicciones.` No podía afirmar nada sobre noviembre más allá de que los 1156 viajes recibieron una tarifa: ni cuánto tardó el servicio, ni cuántas peticiones fallaron, ni si las tarifas se parecían a lo cobrado.

**Respuesta 2 (TODO 1 y 2):** antes de correr la simulación, ¿qué latencia p95 esperas, y cuántos errores de validación? ¿Esperas que la latencia cambie entre la primera y la última semana del mes?

Esperaba una latencia p95 de pocos milisegundos (unos 5 ms: una red pequeña sobre una fila, sin red de por medio con `TestClient`) y pocos errores de validación, los de viajes mal formados que mande la simulación (salieron 3). No esperaba que la latencia cambie entre la primera y la última semana: el costo de predecir no depende de la fecha ni de si el modelo acierta. Salió p50 3.55 ms y p95 4.05 ms.

**Respuesta 3 (TODO 3):** el servicio devuelve `id_prediccion` y lo guarda en el registro. ¿Para qué lo necesita el sistema de cobros? ¿Qué pasaría si solo se guardaran la fecha y la tarifa estimada?

El sistema de cobros guarda el `id_prediccion` junto al viaje para poder unir después, sin ambigüedad, cada tarifa cobrada con la estimación exacta que recibió ese pasajero (y con la versión que la calculó). Si solo se guardaran la fecha y la tarifa estimada, la unión sería por fecha y hora: dos viajes pedidos en el mismo minuto, o un viaje cuya estimación se pidió dos veces, quedarían mal emparejados, y no se podría saber qué estimación corresponde a qué cobro.

**Respuesta 4 (TODO 4):** el MAE en prueba de la versión 1 fue 1.17. Antes de correr `desempeno.py`, ¿qué esperas para cada semana de noviembre?

Esperaba un MAE cerca de 1.17 en todas las semanas (entre 1.1 y 1.3, por el azar de cada semana), si noviembre se parece a octubre. Salió 1.18 y 1.34 en las dos primeras semanas, pero 4.29 y 4.30 desde el 16 de noviembre: 3.7 veces la referencia.

**Lo que mostró el monitoreo:**

| Métrica | Valor |
|---|---|
| Peticiones | 1159 (1156 viajes + 3 mal formados) |
| Latencia p50 / p95 | 3.55 ms / 4.05 ms |
| Errores de validación (422) | 3 |
| Errores de servidor (5xx) | 0 |

| Semana | Viajes | MAE | Veces la referencia (1.17) |
|---|---|---|---|
| 2 de noviembre | 291 | 1.1792 | 1.01 |
| 9 de noviembre | 318 | 1.3403 | 1.15 |
| 16 de noviembre | 308 | 4.2916 | 3.67 |
| 23 de noviembre | 239 | 4.3042 | 3.68 |

El servicio estuvo perfecto todo el mes; el modelo, desde el 16, no.

## Durante el ConcepTest

**Tu voto, antes de discutir en pareja** (A, B, C o D):

Sin letra: las opciones se proyectaron en clase y no están en este README. En palabras: un servicio sano no significa un modelo sano. Hay que medir las dos cosas, y la segunda necesita la verdad.

**Tu razonamiento:**

En noviembre el servicio respondió 1159 peticiones con 0 errores de servidor y una latencia p95 de 4 ms, mientras el MAE pasaba de 1.18 a 4.29. Ninguna métrica del servicio lo mostró. Solo se vio al unir cada predicción con la tarifa cobrada.

**Después de discutir en pareja, ¿cambiaste de voto? ¿Por qué?**

No tengo anotada una discusión en pareja. Cambiaría de posición si la verdad nunca llegara: entonces habría que vigilar señales indirectas, como la distribución de las entradas y de las predicciones.

## Ejercicio 2: el fraude, cuando la verdad tarda tres semanas

Solo o en pareja. Carpeta: [`starter/ejercicio2/`](./starter/ejercicio2/). El servicio de fraude guardó los 5874 pagos que evaluó en noviembre en [`predicciones_fraude.csv`](./starter/ejercicio2/predicciones_fraude.csv): la probabilidad, si mandó el pago a revisión y cuánto tardó. Un fraude se confirma cuando el titular de la tarjeta reclama el cobro, entre 2 y 21 días después; los confirmados están en [`contracargos.csv`](./starter/ejercicio2/contracargos.csv). Hoy es 14 de diciembre. [`monitoreo_fraude.py`](./starter/ejercicio2/monitoreo_fraude.py) arma el reporte del mes. Los pasos 1 a 3 tienen `TODO`: la latencia p95 por día, la tasa de alertas por semana y los fraudes confirmados hasta hoy. Los pasos 4 (el recall de las semanas cuyos fraudes ya se confirmaron) y 5 (las alertas) solo tienen un comentario. Resuelve y corre `python comprobar.py` hasta que los cinco pasos digan `OK`; después, `python monitoreo_fraude.py`.

**Respuesta 1:** el reporte da tres tipos de alerta. ¿Cuáles son de sistema y cuáles de modelo? ¿El día de la latencia alta coincide con alguna semana de recall bajo?

La de latencia es de sistema: el 2026-11-10 la latencia p95 fue 78.2 ms (el umbral es 50; los demás días, ~6 ms). Las otras dos son de modelo: la tasa de alertas (indirecta) bajó a 0.050 la semana del 16 y a 0.046 la del 23, menos del 75% de 0.0758; y el recall (directa) de la semana del 16 fue 0.276, contra 0.661 de prueba. No coinciden: el día lento es de la semana del 9, cuyo recall fue normal (0.736). Un problema del servidor no hizo que el modelo se equivoque.

**Respuesta 2:** la tasa de alertas se puede calcular el mismo día; el recall, tres semanas después. ¿Qué semana mostró primero el problema la tasa de alertas, y cuándo lo confirmó el recall? ¿Por qué la tasa de alertas no alcanza para decir que el modelo empeoró?

La tasa de alertas mostró el problema primero, en la semana del 16 de noviembre (0.050): se puede ver ese mismo domingo 22, o día a día durante la semana. El recall de esa semana lo confirmó recién el 13 de diciembre (su domingo, el 22, más 21 días de demora), y cayó a 0.276. La tasa de alertas sola no alcanza porque menos alertas puede significar que hubo menos intentos de fraude (lo que sería bueno) o que cambiaron los clientes sin que el modelo empeore; solo la verdad dice si se dejaron pasar fraudes.

**Respuesta 3:** ¿por qué el reporte no muestra el recall de la semana del 23 de noviembre, si ya hay fraudes confirmados de esa semana?

Porque todavía no es madura: su domingo es el 29 de noviembre, y un fraude puede confirmarse hasta 21 días después, el 20 de diciembre. Al 14 de diciembre faltan fraudes por confirmar: los que todavía no se reclamaron cuentan como pagos legítimos, así que un recall calculado ahora sale de una parte de los fraudes y puede cambiar cuando lleguen los que faltan. Mostrarlo daría un número que parece definitivo y no lo es.

**Si terminas antes:** cambia `HOY` a `"2026-11-30"` y vuelve a correr. ¿Qué semanas tienen recall? ¿Desde qué día el reporte puede mostrar la caída del recall de la semana del 16?

Con `HOY = "2026-11-30"` solo la semana del 2 de noviembre tiene recall (0.767; madura desde el 29 de noviembre). Las alertas de sistema y de tasa de alertas son las mismas (no necesitan la verdad), pero el reporte no muestra ninguna alerta de recall todavía. La caída del recall de la semana del 16 recién se puede mostrar desde el 13 de diciembre (22 de noviembre + 21 días); probando día por día, la tabla la incluye desde ese día con 0.276.

## Ejercicio 3: el monitoreo de tu proyecto

Usa tu proyecto en [`psets/proyecto/`](../../psets/README.md) y el servicio de las dos sesiones anteriores. Esta vez no hay plantilla.

### Entregable 1: el servicio, instrumentado

- Un middleware que mida la latencia y el código de cada predicción, y una ruta `/metricas` con, al menos, la cantidad de peticiones, los errores de validación, los errores de servidor y la latencia p50 y p95.
- Cada predicción queda en un registro (un archivo JSONL en `monitoreo/`, por ejemplo) con su identificador, el momento, la versión del modelo, la entrada y la salida. Lo que haga falta para unirla después con la verdad tiene que estar en ese registro.
- Pruebas en `servicio/test_api.py` que comprueben que una predicción queda registrada y que `/metricas` separa los errores de validación de los de servidor, con un registro temporal (`tmp_path`).

### Entregable 2: `monitoreo/desempeno.py`

Une el registro con la verdad de tu proyecto y calcula la métrica de la Semana 11 por período (día o semana) y por versión. Si en tu proyecto la verdad no llega, o llega muy tarde, define una métrica que se pueda calcular antes y explica qué te dice y qué no.

### Entregable 3: `docs/monitoreo.md`

Una tabla con cada métrica que vigilas: si es de sistema o de modelo, de dónde sale, cuándo se conoce y con qué umbral alerta.

**¿Cuánto tarda en llegar la verdad en tu proyecto, y qué métrica te avisa mientras tanto?**

El conteo de emergencias de t+3 existe al cerrar ese día, pero el proyecto lo recibe con la publicación mensual de datos abiertos del ECU 911 (la ingesta del PSet 2 es por mes): la verdad de un mes llega unos 30 días después de que termina, entre 30 y 60 días después de cada predicción (`python -m monitoreo.desempeno --hoy AAAA-MM-DD` solo juzga los meses ya publicados). Mientras tanto avisan la tasa de alertas y la probabilidad media del mes (se calculan el mismo día desde `monitoreo/predicciones.jsonl`) y el PSI de `n_emergencias` y `cod_provincia` en `/deriva`. Tabla completa en [`psets/proyecto/docs/monitoreo.md`](../../psets/proyecto/docs/monitoreo.md). El servicio tiene el middleware, `/metricas` y el registro JSONL, con sus pruebas en `servicio/test_api.py` (`test_cada_prediccion_queda_registrada` y `test_metricas_separan_validacion_y_servidor`, con `tmp_path`); `monitoreo/desempeno.py` calcula costo, recall y AP por mes y versión.

**¿Qué falla de tu modelo no vería ninguna de tus métricas de sistema?**

Que alerte en los días equivocados. En la simulación de producción (`monitoreo/simular_produccion.py`, 4240 predicciones), el servicio respondió todo con 0 errores y p95 de 4.57 ms, y aun así en marzo de 2026 no anticipó ninguno de los 15 picos (recall 0) y costó más que no tener modelo (51.94 contra 48.39 por 100 cantón-días); lo mismo en julio de 2025 (0 de 17). Ninguna métrica de sistema cambia por eso: solo se ve cuando llega la verdad.

## Antes de la próxima sesión

**Lectura:** ["Data Drift vs. Concept Drift and Why Monitoring for Them is Important"](https://medium.com/whylabs/data-drift-vs-concept-drift-and-why-monitoring-for-them-is-important-a68c08b141f0), WhyLabs.

Desde el 16 de noviembre, el modelo de la tarifa se equivoca casi cuatro veces más que en prueba. Los viajes que recibe el servicio son del mismo tipo que los de octubre: las mismas zonas, las mismas distancias, las mismas horas. ¿Qué cambió, entonces? ¿Lo hubieras detectado mirando solo los viajes que llegan?

Cambió la relación entre el viaje y la tarifa, no los viajes: con las mismas zonas, distancias y horas, ahora se cobra más por el mismo viaje (por ejemplo, un aumento de la tarifa por taxímetro). Es deriva conceptual. Mirando solo los viajes que llegan no lo habría detectado, porque su distribución es la de octubre; solo aparece al comparar lo estimado con lo cobrado (el MAE por semana), y en particular en los viajes de taxímetro y no en los de tarifa fija.
