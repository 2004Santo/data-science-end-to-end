# Semana 9, Sesión 1: Ingeniería de características: principios aplicados

> Objetivo de la sesión: explicar por qué una misma variable cruda puede necesitar codificaciones distintas según el modelo que la consuma, y diseñar al menos dos features derivadas para el dataset de tu proyecto.

**Lectura previa de esta sesión:** ["Feature Engineering that Makes Business Sense"](https://towardsdatascience.com/feature-engineering-that-makes-business-sense-419b9403236e/), Towards Data Science.

**Referencia de esta sesión:** *Designing Machine Learning Systems*, Chip Huyen (O'Reilly, 2022), Capítulo 5: Feature Engineering.

## Requisitos antes de esta sesión

pandas y matplotlib, de la sesión pasada. numpy se instala junto con pandas; verifica con:

```
python3 -c "import numpy; print(numpy.__version__)"
```

Ten a mano tu notebook de exploración de la Semana 8, Sesión 2: las features de hoy salen de tus 3 hallazgos.

Los laboratorios de hoy siguen siendo notebooks: diseñar una feature es probar varias ideas y mirar cuál aporta. La próxima sesión, las features que se queden pasan a un script, que es lo que corre en producción.

## Antes de empezar

A partir de la lectura previa:

**Según el artículo, ¿qué diferencia a una feature que tiene sentido de negocio de una que solo mejora una métrica?**

Una feature con sentido de negocio traduce algo que se sabe del dominio (una regla, un comportamiento, un costo) en una columna que se puede explicar y que va a seguir siendo verdad en producción. Una que solo mejora una métrica puede ser una coincidencia de los datos de entrenamiento, o peor, una fuga de información: sube el número en la evaluación, pero nadie sabe explicar por qué funciona ni si seguirá funcionando.

**Elige uno de los ejemplos del artículo: ¿qué conocimiento del negocio traduce a una columna, y cómo?**

El de las fechas: el negocio sabe que el comportamiento cambia según el momento (día de la semana, fin de semana, feriados, horas de mayor actividad). Eso se traduce a columnas derivadas de la marca de tiempo (día de la semana, una bandera de fin de semana o de feriado, la hora como ciclo) en lugar de dejar la fecha cruda, que el modelo no sabe interpretar.

## Pregunta de apertura

La exploración encontró dos patrones que no existen como columnas: la tarifa fija entre JFK y Manhattan, y viajes que cuestan más por kilómetro a ciertas horas. El modelo solo ve columnas. ¿Cómo le das esa información?

Construyendo columnas nuevas a partir de las que ya existen. Para la tarifa fija, una columna `es_tarifa_fija` que vale 1 cuando el viaje va de JFK a una zona de Manhattan o al revés (sale de `zona_origen` y `zona_destino`). Para el costo por hora, se extrae de `fecha_hora_inicio` la hora, el día de la semana y una bandera `es_hora_pico`, y la hora se codifica como ciclo (seno y coseno).

## Ejercicio 1: features de fecha y hora

Notebook: [`starter/ejercicio1_features_tiempo.ipynb`](./starter/ejercicio1_features_tiempo.ipynb), sobre [`starter/viajes_taxi.csv`](./starter/viajes_taxi.csv), el mismo dataset de la sesión pasada. Ya quita los errores confirmados, convierte `fecha_hora_inicio` y compara la tarifa por kilómetro según la hora pico; faltan 4 `TODO`: hora, día de la semana, fin de semana, hora pico y la hora como ciclo. Córrelo completo una vez antes de tocar nada (**Run All**).

**Respuesta 1 (TODO 4), antes de ver la solución:** si dejas la hora como un número del 0 al 23, ¿qué tan lejos queda la hora 23 de la hora 0 para un modelo que mide distancias entre números? ¿Y en el reloj?

Como número, la 23 y la 0 están a 23 unidades, lo más lejos posible. En el reloj están a 1 hora. Por eso se convierte la hora en un ciclo con seno y coseno (`hora_sin`, `hora_cos`): con eso la 23 queda junto a la 0.

**Respuesta 2 (TODO 3):** sin el TODO 3, el Paso 4 muestra un solo grupo. Con la hora pico construida, ¿esperas que la tarifa por kilómetro sea más alta o más baja en hora pico? ¿Por qué, si la tarifa depende de la distancia y de la duración?

Más alta. La tarifa cobra por distancia y también por tiempo, y en hora pico hay más tráfico: cada kilómetro tarda más y por eso cuesta más. La salida lo confirma: la mediana sube de 3.22 a 3.52 USD por km.

**Respuesta 3:** la duración del viaje no existe al pedir el taxi, pero la hora sí. ¿Qué parte de lo que la duración le diría al modelo puede traer `es_hora_pico`?

El tráfico. La duración es alta cuando hay tráfico, y en hora pico hay más tráfico. En los datos, en hora pico la mediana es 3.64 min por km frente a 2.79 fuera de ella, así que `es_hora_pico` le da al modelo una parte de esa información sin usar algo que todavía no existe al pedir el taxi.

**Lo que confirmó la salida, TODO por TODO:**

- TODO 1 y 2: `hora` y `dia_semana` salen de `fecha_hora_inicio` (0 es lunes), y `es_fin_de_semana` vale 1 en sábado y domingo. Quedan 2975 viajes sin los errores confirmados.
- TODO 3: `es_hora_pico` vale 1 en 888 viajes (lunes a viernes, de 7 a 9 y de 16 a 19). En el Paso 4, sin tarifa fija ni distancia 0, la mediana de la tarifa por km es 3.22 USD fuera de hora pico y 3.52 en hora pico.
- TODO 4: con `hora_sin` y `hora_cos`, en el Paso 5 la 23 y la 0 quedan a 0.26, la misma distancia que la 11 y la 12. Como número, la primera pareja está a 23 y la segunda a 1.

## Durante el ConcepTest

**Tu voto, antes de discutir en pareja** (A, B, C o D):

Sin letra: las opciones se proyectaron en clase y no están en este README. En palabras: una feature sirve si se puede calcular en el momento de predecir, y su codificación no debe decirle al modelo algo falso.

**Tu razonamiento:**

La duración tiene correlación de 0.96 con la tarifa y no se puede usar, porque no existe al pedir el taxi. La hora sí existe, pero como número pone la 23 y la 0 a 23 unidades de distancia; con seno y coseno quedan a 0.26, igual que dos horas seguidas cualesquiera.

**Después de discutir en pareja, ¿cambiaste de voto? ¿Por qué?**

No tengo anotada una discusión en pareja. Cambiaría de posición si el modelo se usara después del viaje, por ejemplo para revisar cobros: ahí la duración ya se conoce.

## Ejercicio 2: zona, codificación y disponibilidad

Solo o en pareja. Notebook: [`starter/ejercicio2_features_zona.ipynb`](./starter/ejercicio2_features_zona.ipynb), sobre el mismo `viajes_taxi.csv`. Completa los 4 `TODO`. La última celda imprime una comprobación por TODO: complétalos hasta que todas digan `OK`.

**Respuesta 1:** ¿cuántos viajes tienen `es_tarifa_fija` en 1, y qué tarifa mínima y máxima tienen? ¿Qué te dice eso sobre lo que un modelo lineal puede aprender con esta columna?

300 viajes, todos con tarifa mínima y máxima de 70 USD. En esos viajes la tarifa no depende de la distancia. Con esta columna un modelo lineal puede aprender un ajuste para ese grupo, pero no la regla completa "si es tarifa fija, cobra 70 sin importar la distancia", porque la distancia sigue sumando en la recta. Un árbol de decisión sí podría separar ese grupo por completo.

**Respuesta 2:** ¿cuántas columnas crea one-hot para la zona de origen, y cuántas la codificación ordinal? Si el modelo es una regresión lineal, ¿cuál de las dos usarías, y por qué la otra le da información falsa?

One-hot crea 8 columnas, una por zona. La ordinal crea 1 sola columna con números del 0 al 7. Para una regresión lineal usaría one-hot. La ordinal le dice al modelo que las zonas tienen un orden y distancias entre sí (por ejemplo, que Upper West Side = 7 está más lejos de Brooklyn = 0 que Harlem = 1), y eso es falso: el orden solo sale del alfabeto.

**Respuesta 3:** ¿qué columnas del dataset no existen al pedir el taxi? ¿Qué pasaría con el modelo si las usaras para entrenar?

`duracion_min` y `propina` no existen al pedir el taxi, y `tarifa` es lo que se predice. Si se entrena con la duración o la propina hay fuga de información: el modelo se ve excelente en la evaluación (la duración tiene correlación 0.96 con la tarifa), pero en producción esa columna no está y el modelo falla.

## Ejercicio 3: dos features para tu proyecto

Usa el mismo archivo de tu exploración de la Semana 8 y copia la plantilla [`plantilla-features/features_proyecto.ipynb`](./plantilla-features/features_proyecto.ipynb) a `psets/proyecto/modelado/`, al lado de tu notebook de exploración. Todo lo que pide este ejercicio queda en el notebook: el código de cada feature, la evidencia y la justificación en las celdas de texto.

### Paso 1: el momento de la predicción (5 minutos)

En la primera celda de texto, escribe qué predice tu modelo y en qué momento: qué información existe en ese instante y cuál todavía no.

### Paso 2: construye las 2 features (15 minutos)

Crea 2 columnas nuevas, derivadas de las existentes, cada una en su celda y con su evidencia (una correlación, una diferencia de promedios). Al menos una tiene que salir de uno de tus hallazgos de la exploración. Si pruebas una idea que no aporta, deja la celda y escribe por qué la descartas: también es evidencia.

### Paso 3: justifica cada feature (5 minutos)

Debajo de cada feature: de qué hallazgo o conocimiento del dominio sale, qué evidencia muestra que aporta, y por qué existe en el momento de predecir. Si alguna es categórica, di qué codificación usarías según el modelo que planeas entrenar. Antes de hacer commit, reinicia el kernel y corre todo.

**Ruta de tu notebook de features en tu fork:**

[`psets/proyecto/modelado/features_proyecto.ipynb`](../../psets/proyecto/modelado/features_proyecto.ipynb). Las dos features son `lag_4d` (emergencias del mismo cantón 4 días antes, mismo día de la semana que t+3; correlación con el objetivo 0,73 en Quito, 0,85 en Guayaquil y 0,66 en Cuenca) y `dia_semana_t3` (día de la semana del día que se predice; el objetivo promedio va de 391,5 el martes a 555,8 el domingo).

## Antes de la próxima sesión

**Lectura:** ["The Dreaded Antagonist: Data Leakage in Machine Learning"](https://towardsdatascience.com/the-dreaded-antagonist-data-leakage-in-machine-learning-5f08679852cc/), Towards Data Science.

Para escalar la distancia antes de entrenar, le restas la media y la divides por la desviación estándar. ¿Con qué viajes calculas esa media: con todos, o solo con los de entrenamiento? ¿Cambia algo?

Solo con los de entrenamiento. Si se usa la media de todos los viajes, el conjunto de prueba ya influyó en cómo se preparan los datos de entrenamiento: es una fuga de información, aunque sea pequeña. Con 3000 viajes el número casi no cambia, pero la evaluación deja de ser honesta, porque en producción los viajes nuevos no estarán en esa media.
