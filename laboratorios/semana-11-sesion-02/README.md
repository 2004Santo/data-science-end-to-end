# Semana 11, Sesión 2: Esquemas de validación y evaluación de modelos

> Objetivo de la sesión: seleccionar un esquema de validación adecuado al contexto de los datos de tu proyecto (aleatorio, temporal, por grupo) y elegir la métrica de evaluación correcta según el costo relativo de cada tipo de error.

**Lectura previa de esta sesión:** ["How Metrics (and LLMs) Can Trick You: A Field Guide to Paradoxes"](https://towardsdatascience.com/how-metrics-and-llms-can-trick-you-a-field-guide-to-paradoxes/), Towards Data Science.

**Referencia de esta sesión:** *Designing Machine Learning Systems*, Chip Huyen, capítulo 6 (desarrollo y evaluación de modelos offline).

## Requisitos antes de esta sesión

Nada nuevo que instalar: todo lo de hoy está en scikit-learn. Ten a mano tu `pipeline_proyecto.py` y el modelo final que elegiste la sesión pasada. Los laboratorios de hoy son notebooks, como los de la Semana 10 y la sesión pasada.

## Antes de empezar

A partir de la lectura previa:

**Según el artículo, ¿qué es la paradoja de la exactitud (accuracy paradox)? ¿Qué métricas recomienda en su lugar?**

Es cuando un modelo tiene alta exactitud (accuracy) sin ser útil: si una clase es muy poco frecuente, predecir siempre la clase mayoritaria da una accuracy altísima y no detecta ni un caso de la clase que importa. En su lugar recomienda métricas que miran la clase poco frecuente: precision, recall, F1, la matriz de confusión y el área bajo la curva precision-recall, o una métrica de costo según lo que cuesta cada tipo de error.

**El artículo cita la ley de Goodhart: "cuando una medida se convierte en objetivo, deja de ser una buena medida". ¿Qué ejemplo da, y qué tiene que ver con elegir un modelo por una sola métrica?**

Cuando se optimiza un número, se termina ajustando el número y no lo que representaba (el ejemplo clásico es el de los incentivos que premian la cifra reportada y producen el comportamiento contrario al buscado). Con modelos pasa lo mismo: si se elige solo por la menor métrica en un conjunto de prueba, se termina premiando al modelo que mejor se ajustó a esos 595 viajes, aunque la diferencia sea ruido o aunque la métrica no refleje el costo real de los errores.

## Pregunta de apertura

La sesión pasada elegiste el modelo con menor error sobre los 595 viajes de prueba. ¿Cuánto cambiaría ese error si la división hubiera sido otra? ¿Lo viste en algún lado del registro?

No lo sé con una sola división, y no se veía en el registro: cada corrida mide una sola división. Lo único que lo sugería es la corrida del compañero: el mismo gradient boosting pasó de 1.2754 (semilla 42) a 1.1867 (semilla 7), una diferencia de 0.09, parecida a la que separaba a los modelos. El error depende bastante de qué viajes caen en prueba.

## Ejercicio 1: tres formas de validar el mismo modelo

Notebook: [`starter/ejercicio1_validacion.ipynb`](./starter/ejercicio1_validacion.ipynb), sobre [`starter/viajes_features.csv`](./starter/viajes_features.csv), con la preparación de [`starter/preparacion_taxis.py`](./starter/preparacion_taxis.py). Ya trae una función `evaluar` que corre una validación cruzada con el esquema que le pases y guarda el error de cada pliegue. Los 4 `TODO` son tres esquemas de validación y dos métricas. Córrelo completo una vez antes de tocar nada (**Run All**).

**Respuesta 1 (TODO 1):** con una sola división, el gradient boosting dio 1.2754 y el bosque 1.3016. Con 5 pliegues al azar, ¿esperas que los cinco errores del gradient boosting sean parecidos entre sí? ¿Cuánto esperas que varíen?

Parecidos pero no iguales: espero que varíen unos ±0.05 alrededor de 1.25, porque cada pliegue tiene 595 viajes distintos. Salieron entre 1.16 y 1.28 (promedio 1.2288, desviación 0.036): la variación entre pliegues (0.12) es mayor que la diferencia entre el gradient boosting y el bosque con una sola división (0.026).

**Respuesta 2 (TODO 2):** en la validación temporal, cada pliegue entrena con los viajes anteriores y valida con los siguientes. ¿Esperas un error mayor o menor que con pliegues al azar? ¿Por qué?

Mayor: cada pliegue valida con viajes posteriores a los que vio, y en los primeros pliegues entrena con pocos viajes, mientras que al azar entrena con viajes de todo el periodo, incluidos vecinos de los de validación. Salió 1.3099 (desviación 0.069) contra 1.2288 al azar.

**Respuesta 3 (TODO 3):** en la validación por zona, ninguna zona de origen aparece a la vez en entrenamiento y en validación. ¿Qué pliegue crees que va a tener el peor error?

El pliegue que deja afuera JFK Airport, porque la tarifa fija de 70 dólares solo aparece en viajes desde o hacia JFK: si el modelo nunca vio salir viajes de JFK, no sabe que esos viajes cobran 70 sin importar la distancia. Así fue: el pliegue 5 (Brooklyn y JFK) tuvo 6.43, contra 1.19-1.31 de los demás.

**Respuesta 4 (TODO 4):** la app muestra una tarifa estimada antes del viaje, y el pasajero reclama si la real sale más de 20% por encima. ¿Qué métrica dice mejor cuántos reclamos va a haber: el MAE, el RMSE, o el porcentaje de viajes subestimados en más de 20%?

El porcentaje de viajes subestimados en más de 20%, porque cuenta exactamente lo que genera un reclamo. El MAE promedia errores en los dos sentidos y en dólares (1.2754), y el RMSE (1.9213) castiga más los errores grandes, pero ninguno distingue sobreestimar de subestimar ni el 20%: con el gradient boosting, el 4.37% de los viajes de prueba se subestima en más de 20%, unos 4 reclamos por cada 100 viajes.

**Lo que confirmó la tabla, esquema por esquema:**

| Esquema | Promedio | Desviación | Peor pliegue |
|---|---|---|---|
| Al azar, gradient boosting | 1.2288 | 0.0361 | 1.28 |
| Al azar, bosque | 1.2887 | 0.0286 | 1.33 |
| Temporal, gradient boosting | 1.3099 | 0.0693 | 1.40 |
| Por zona, gradient boosting | 2.2996 | 2.0648 | 6.43 (Brooklyn y JFK) |

Paso 4: MAE 1.2754, RMSE 1.9213, 4.37% de viajes subestimados en más de 20%.

## Durante los ConcepTests

**ConcepTest 1. Tu voto, antes de discutir en pareja** (A, B, C o D):

Sin letra: las opciones se proyectaron en clase y no están en este README. En palabras: la validación tiene que imitar el uso real. Si el modelo predice el futuro, se entrena con el pasado y se valida con lo que viene después.

**Tu razonamiento:**

En mi proyecto, con pliegues al azar la AP fue 0.235; con pliegues temporales, 0.161, y en la prueba real, 0.141. La división al azar mezcla días vecinos y muestra un desempeño que no se va a repetir.

**Después de discutir en pareja, ¿cambiaste de voto? ¿Por qué?**

No tengo anotada una discusión en pareja. Cambiaría de posición si cada fila fuera independiente de las demás y del tiempo: ahí una división al azar, estratificada si la clase es poco frecuente, es válida.

**ConcepTest 2. Tu voto, antes de discutir en pareja** (A, B, C o D):

Sin letra: las opciones se proyectaron en clase y no están en este README. En palabras: con clases desbalanceadas la accuracy engaña, y el umbral se elige por el costo de cada error, no por costumbre en 0.5.

**Tu razonamiento:**

Nunca predecir fraude tiene 95% de accuracy y 0 de recall. Con 40 dólares por fraude perdido y 3 por falsa alarma, el umbral 0.1 costó 5546 dólares y el 0.5, 6402. Si la falsa alarma costara 20, convendría el 0.5: el umbral depende del costo, no del modelo.

## Ejercicio 2: el 95% que no detecta nada

Solo o en pareja. Notebook: [`starter/ejercicio2_fraude_y_umbral.ipynb`](./starter/ejercicio2_fraude_y_umbral.ipynb), sobre [`starter/pagos_taxi.csv`](./starter/pagos_taxi.csv): 6000 pagos de la app de taxis, de los que unos 300 resultaron fraudulentos. Mismo esqueleto del Ejercicio 1, con un problema de clasificación. Los pasos 1 a 3 tienen `TODO`; los pasos 4 y 5 solo tienen la comprobación. Complétalos hasta que todas digan `OK`.

**Respuesta 1:** ¿qué accuracy tiene la línea base que nunca predice fraude? ¿Y qué recall?

Accuracy 0.9508 y recall 0: acierta en el 95% de los pagos porque el 95% son legítimos, y no detecta ni un fraude.

**Respuesta 2:** ¿cuánto mejora la accuracy del gradient boosting sobre la línea base, y cuánto mejora el recall? ¿Cuál de los dos números describe mejor lo que gana la empresa?

La accuracy sube de 0.9508 a 0.9712 (+0.02); el recall sube de 0 a 0.4610: detecta casi la mitad de los fraudes (con precision 0.9051). El recall describe mejor lo que gana la empresa, porque cada fraude detectado ahorra un contracargo; la accuracy apenas se mueve porque los fraudes son el 5% de los pagos.

**Respuesta 3:** con el umbral 0.5, ¿cuántos fraudes deja pasar el gradient boosting? ¿Qué umbral eligió el paso 5, y cuántos fraudes y falsas alarmas tiene con ese umbral?

Con umbral 0.5 deja pasar 159 de los 295 fraudes, con solo 14 falsas alarmas. El paso 5 eligió el umbral 0.1: deja pasar 122 fraudes y marca 222 falsas alarmas, con un costo de 5546 dólares contra 6402 con 0.5. Conviene marcar más pagos porque un fraude no detectado cuesta 40 y una falsa alarma 3.

**Si terminas antes:** si la revisión manual de una falsa alarma costara 20 dólares en vez de 3, ¿el umbral elegido sube o baja? Cambia la constante y comprueba.

Sube. Con 20 dólares por falsa alarma, los costos quedan: 0.05 → 15 780, 0.1 → 9320, 0.15 → 7820, 0.2 → 7300, 0.3 → 6780 y 0.5 → 6640. El umbral elegido pasa a 0.5: cuando las falsas alarmas son caras, conviene marcar solo los pagos con probabilidad alta.

## Ejercicio 3: la validación y la métrica de tu proyecto

Usa tu `pipeline_proyecto.py` y el modelo final de la sesión pasada. Esta vez no hay plantilla.

### Entregable 1: `validacion_proyecto.ipynb`

Un notebook, al lado de tu `pipeline_proyecto.py`, que evalúe tu modelo final (y el segundo mejor) con validación cruzada, con dos esquemas: el que corresponde a tus datos (temporal si predices el futuro, por grupo si la misma entidad aparece muchas veces, estratificado si clasificas una clase poco frecuente) y uno al azar, para comparar. El notebook guarda una tabla con el promedio, la desviación y cada pliegue.

### Entregable 2: la métrica del negocio

Escribe qué error es más caro en tu proyecto (sobreestimar o subestimar, un falso positivo o un falso negativo) y cuánto, aunque sea aproximado. Calcula en el mismo notebook una métrica que refleje ese costo, además de la métrica que venías usando.

### Entregable 3: respuestas

**¿Qué esquema de validación corresponde a tu proyecto, y por qué?**

Temporal, por bloques de fechas: cada pliegue entrena con los días anteriores y valida con los siguientes, y todos los cantones de un mismo día quedan del mismo lado. El modelo predice t+3 desde t, la tasa de alta demanda baja con los años (Hallazgo 3) y los días vecinos se parecen mucho, así que dividir al azar filtra información del futuro y de días casi iguales. Notebook: [`psets/proyecto/modelado/validacion_proyecto.ipynb`](../../psets/proyecto/modelado/validacion_proyecto.ipynb), tabla en `validacion_proyecto.csv`.

**¿Cambió la conclusión entre el esquema al azar y el tuyo? Muestra los números.**

Sí cambió el nivel, no el orden. AP en validación cruzada, dentro del periodo de entrenamiento:

| | Temporal | Al azar |
|---|---|---|
| Gradient boosting | 0.161 ± 0.057 (pliegues 0.144, 0.153, 0.096, 0.143, 0.268) | 0.235 ± 0.013 |
| Red neuronal | 0.149 ± 0.043 | 0.216 ± 0.013 |

Al azar el modelo parece casi 50% mejor y muy estable; con el esquema temporal la AP baja a 0.16 y varía mucho entre periodos, más cerca de la AP real en la prueba posterior a julio de 2025 (0.141).

**¿La diferencia entre tu modelo final y el segundo es mayor que la variación entre pliegues? ¿Sigues eligiendo el mismo?**

No. En temporal la diferencia entre el gradient boosting y la red es 0.012, contra desviaciones de 0.057 y 0.043 entre pliegues, y por pliegue gana uno u otro (en el tercero gana la red, 0.151 contra 0.096). Sigo eligiendo el gradient boosting, pero por entrenar 3 veces más rápido y ser más explicable, no porque la métrica demuestre que es mejor.

**¿Qué métrica del negocio elegiste, y qué dice que no decía la anterior?**

El costo por cada 100 cantón-días, con un falso negativo (no anticipar un pico de demanda: personal insuficiente y respuestas más lentas) que cuesta 10 veces un falso positivo (un refuerzo de turno innecesario). La AP decía que el modelo ordena los días mejor que el azar (0.141 contra 0.064), pero no si sirve para decidir. La métrica de negocio dice que con el umbral por defecto 0.5 el modelo casi no alerta (3 de 270 picos en prueba) y cuesta lo mismo que no tener modelo (62.97 contra 63.68); con el umbral 0.1 elegido en validación detecta 76 de 270 picos, con 464 falsas alarmas, y el costo baja a 56.70, un 11% menos.

## Antes de la próxima sesión

**Lectura:** ["MLOps: Batch vs Online ML Systems"](https://medium.com/mlops-republic/mlops-batch-vs-online-ml-system-cbacee834837), MLOps Republic.

La app de taxis usa dos modelos: uno estima la tarifa antes de pedir el viaje, otro decide si un pago es fraude. ¿Alguno de los dos se podría calcular una vez por noche para todos los casos posibles? ¿Cuál tiene que responder en el momento, y en cuánto tiempo?

El de fraude no: depende del pago concreto (monto, tarjeta, intentos fallidos), que solo existe en el momento, y tiene que responder antes de aprobar el pago, en menos de un segundo. El de tarifa en parte sí: si solo usara zonas, hora y día, se podría precalcular cada noche una tabla para todas las combinaciones; pero la distancia de cada viaje y las condiciones del momento hacen que convenga calcularla al pedir el taxi, también en menos de un segundo para que la app la muestre de inmediato.
