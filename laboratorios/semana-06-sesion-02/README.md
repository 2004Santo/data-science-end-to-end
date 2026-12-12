# Semana 6, Sesión 2: Procesamiento en tiempo real: ¿lo necesita el proyecto?

> Objetivo de la sesión: decidir si tu proyecto necesita procesamiento en tiempo real, y producir/consumir un flujo simple de eventos con una herramienta de streaming.

**Lectura previa de esta sesión:** ["Introduction to Streaming for Data Scientists"](https://huyenchip.com/2022/08/03/stream-processing-for-data-scientists.html), Chip Huyen.

**Referencia de esta sesión:** ["Batch or Stream? The Eternal Data Processing Dilemma" (Towards Data Science)](https://towardsdatascience.com/batch-or-stream-the-ethernal-data-processing-dilemma/). Este laboratorio usa Redpanda en vez de Apache Kafka con Zookeeper: un solo binario que habla el mismo protocolo de red que Kafka, así que cualquier cliente de Kafka (incluida la librería de Python de este laboratorio) se conecta sin cambios. Es el mismo criterio que ya usó este curso con DuckDB en vez de BigQuery (Semana 5): la herramienta real de la industria es la referencia, y el laboratorio usa la alternativa más simple de levantar en una sola laptop sin perder compatibilidad de protocolo. La misma edición de Data Engineering Zoomcamp que ya sirve de referencia a este curso usa Redpanda en su propio módulo de streaming.

## Requisitos antes de esta sesión

1. **Docker y Docker Compose**, los mismos de la Semana 3.
2. **El cliente de Python para Kafka (`kafka-python`):** ya viene en el Codespace. En tu laptop, instálalo con `pip install -r requirements.txt` desde la raíz del repositorio.
3. Levanta Redpanda desde este laboratorio:
   ```
   docker compose up -d
   ```
   El archivo [`starter/docker-compose.yml`](./starter/docker-compose.yml) levanta un solo broker de Redpanda, escuchando en el puerto `9092`, el mismo puerto estándar de Kafka. Verifica que el contenedor arrancó con `docker compose ps`.

## Antes de empezar

A partir de la lectura previa:

**Según el artículo, ¿qué gana un sistema al procesar eventos uno por uno o en microlotes, frente a esperar y procesarlos todos juntos?**

Reacciona antes y evita trabajo repetido. Para calcular el promedio de los últimos 30 minutos, un proceso con estado solo suma lo que llegó desde el último cálculo, en vez de volver a leer toda la ventana. Importa en predicciones en línea y en monitoreo, donde un modelo roto se detecta en minutos y no en el siguiente lote.

**El artículo advierte que streaming no es gratis: agrega complejidad operativa real. ¿Qué tipo de complejidad menciona, comparado con un job de batch?**

Es más difícil técnica y operativamente. El sistema no termina nunca, así que hay que mantenerlo arriba y vigilarlo, guardar su estado y recuperarlo si se cae. Los eventos pueden llegar tarde, repetidos o en desorden, y el resultado cambia según el momento en que se consulta. Un job de batch, si falla, se vuelve a correr.

## Caso de apertura

Un compañero de clase construye un sistema de recomendación de productos y quiere que se actualice apenas un cliente hace clic en algo. Otro construye un modelo que predice el precio de una casa a partir de datos que se publican una vez al mes. ¿Cuál de los dos proyectos se beneficia de procesar los datos en tiempo real, y cuál no gana nada haciéndolo?

El recomendador se beneficia: el clic dice qué quiere el cliente ahora, y en una hora ya se fue. El precio de las casas no gana nada: los datos cambian una vez al mes, y procesarlos en tiempo real sería mantener un sistema encendido esperando un dato que no llega.

## Ejercicio 1: producir y consumir pedidos

Archivos: [`starter/ejercicio1_productor.py`](./starter/ejercicio1_productor.py), que arma 10 pedidos, y [`starter/ejercicio1_consumidor.py`](./starter/ejercicio1_consumidor.py), que los lee del tópico `pedidos` y los cuenta por categoría. Los dos ya corren contra Redpanda, pero tienen 4 `TODO` entre los dos. Córrelos en orden antes de tocar nada:

```
cd laboratorios/semana-06-sesion-02/starter
python3 ejercicio1_productor.py
python3 ejercicio1_consumidor.py
```

**Respuesta 1 (TODO 1), antes de ver la solución:** el productor imprimió los 10 eventos y el consumidor no recibió ninguno. ¿Qué le falta al productor?

Enviarlo. El `print` solo muestra el evento en la terminal; falta `productor.send("pedidos", value=evento)`.

**Respuesta 2 (TODO 2):** con el TODO 1 resuelto, el consumidor sigue sin recibir nada si lo corres después del productor, pero sí los recibe si ya estaba corriendo cuando el productor publicó. ¿Por qué?

Por la posición desde la que lee. Un consumidor sin historial empieza, por defecto, en el final del tópico (`latest`): solo ve lo que llegue después de conectarse. Los mensajes viejos siguen guardados. Con `auto_offset_reset="earliest"` empieza desde el primero.

**Respuesta 3 (TODO 3):** ahora el consumidor imprime `b'{"id_pedido": 1, ...}'`. ¿Qué dos pasos de `serializar_evento` tiene que deshacer `deserializar_evento`, y en qué orden?

`serializar_evento` convierte el diccionario a texto JSON y después el texto a bytes. Hay que deshacerlo al revés: primero `decode("utf-8")`, de bytes a texto, y después `json.loads`, de texto a diccionario.

**Respuesta 4 (TODO 4):** si corres el consumidor una segunda vez, ¿vuelve a mostrar los 10 eventos? Y si corres el productor otra vez, ¿el tópico queda con 10 o con 20?

Sí, los vuelve a mostrar: leer no borra los mensajes, y este consumidor no tiene `group_id`, así que no guarda hasta dónde llegó. Al correr el productor otra vez, el tópico queda con 20: Kafka agrega, no reemplaza.

**Lo que confirmó la salida, TODO por TODO:**

- Sin resolver: `Resumen final: {}`, sin ningún evento recibido.
- TODO 1: el productor ya publica, y el consumidor sigue en `{}` porque llegó después.
- TODO 2: recibe los 10 eventos, pero como bytes: `b'{"id_pedido": 10, ...}'`.
- TODO 3 y 4: `{'hogar': 4, 'ropa': 3, 'electronica': 3}`.
- Consumidor por segunda vez: igual, `{'hogar': 4, 'ropa': 3, 'electronica': 3}`.
- Después de correr el productor otra vez: `{'hogar': 8, 'ropa': 6, 'electronica': 6}`, los 20 eventos.

## Durante el ConcepTest

**Tu voto, antes de discutir en pareja** (A, B, C o D):

Sin letra: las opciones se proyectaron en clase y no están en este README. En palabras: el tópico guarda los mensajes y cada grupo de consumidores lleva su propia posición. Dos consumidores de grupos distintos reciben todo; dos del mismo grupo se reparten las particiones.

**Tu razonamiento:**

Lo comprobé con dos consumidores a la vez, sin `group_id`: los dos recibieron las 8 lecturas. Eso permite que un equipo cuente pedidos y otro detecte fraude con el mismo flujo, sin estorbarse.

**Después de discutir en pareja, ¿cambiaste de voto? ¿Por qué?**

No tengo anotada una discusión en pareja. Cambiaría de posición si leer un mensaje lo borrara del tópico, y el Ejercicio 1 mostró que no.

## Ejercicio 2: alertas de temperatura

Solo o en pareja. Archivos: [`starter/ejercicio2_productor.py`](./starter/ejercicio2_productor.py), que arma 8 lecturas de tres sensores, y [`starter/ejercicio2_consumidor.py`](./starter/ejercicio2_consumidor.py), que las lee del tópico `lecturas`. Son los mismos cuatro pasos del Ejercicio 1, más uno nuevo (TODO 5): una alerta cuando la temperatura pasa de 30 grados. Al final, el consumidor imprime una comprobación por TODO: complétalos hasta que todas digan `OK`.

```
python3 ejercicio2_productor.py
python3 ejercicio2_consumidor.py
```

**Respuesta 1:** ¿cuántas alertas aparecieron, de qué sensor, y en qué momento las imprimió el consumidor: al final, o a medida que llegaba cada lectura?

2, las dos de `techo`: 31.5 y 33.0 grados. Las imprimió a medida que llegaban, justo después de consumir cada lectura, no al final. Esa es la diferencia con un reporte en batch.

**Respuesta 2:** si el productor corriera todo el día enviando una lectura por minuto, ¿en qué cambiaría tu consumidor? ¿Seguiría teniendo sentido `consumer_timeout_ms`?

`consumer_timeout_ms` dejaría de tener sentido: con 10 segundos de espera y una lectura por minuto, el consumidor terminaría antes de la segunda. Habría que quitarlo y dejarlo corriendo siempre. También necesitaría un `group_id`, para retomar donde quedó si se reinicia; algo que lo levante si se cae; y guardar las alertas afuera, porque la lista en memoria crecería sin límite y se perdería.

**Si terminas antes:** abre dos terminales y corre el consumidor del Ejercicio 2 en las dos al mismo tiempo, y después el productor. ¿Las dos reciben las 8 lecturas, o se las reparten? Compáralo con tu voto del ConcepTest.

Las dos recibieron las 8 lecturas y las 2 alertas. Como no tienen `group_id`, cada una lee el tópico por su cuenta. Con el mismo `group_id` se lo repartirían, pero este tópico tiene una sola partición: una recibiría todo y la otra nada.

## Ejercicio 3: tu propio proyecto, ¿streaming o batch?

Aplica las dos preguntas que decidieron el caso de apertura a tu propio proyecto, y produce/consume al menos un evento representativo de tu proyecto con Redpanda. Parte de la plantilla [`plantilla-kafka/`](./plantilla-kafka/), que trae los `TODO` marcados en `productor.py` y `consumidor.py` en vez del código en blanco: copia los dos archivos a `psets/proyecto/procesamiento/` y complétalos ahí.

### Paso 1: responde las dos preguntas de decisión para tu proyecto (5 minutos)

¿La decisión que tu proyecto habilita pierde valor si se toma con datos de hace una hora, un día o una semana? ¿Los datos de tu proyecto llegan de forma continua e impredecible, o en bloques ya definidos?

- ¿Pierde valor con el tiempo? Con una hora, no; con un día, poco; con una semana, sí. La alerta es para dentro de 3 días, y quien arma turnos la necesita a la mañana siguiente del cierre del día.
- ¿Cómo llegan los datos? Las llamadas al 911 ocurren de forma continua, pero el proyecto las recibe en bloques: un archivo por mes en el portal de datos abiertos.

Conclusión: batch. Tener streaming sobre un archivo mensual no adelanta nada. Cambiaría si el objetivo fuera detectar un pico mientras ocurre y hubiera acceso al sistema de llamadas.

### Paso 2: escribe tu productor (7 minutos)

Reemplaza el tópico y los eventos de ejemplo por al menos un evento representativo de tu propio proyecto.

Tópico `ecu911.cierre_diario`. Seis eventos, uno por cantón al cerrar el día: Cuenca, Quito y Nangaritza, con sus conteos reales del 29 y 30 de agosto de 2026. Por ejemplo, `{"cod_canton": "1701", "canton": "QUITO", "fecha": "2026-08-29", "n_emergencias": 2480}`. Está en [`productor.py`](../semana-07-sesion-01/proyecto/procesamiento/productor.py).

### Paso 3: escribe tu consumidor y confirma que recibe lo publicado (8 minutos)

Recibió los 6 eventos y comparó cada uno con el percentil 90 de su cantón para ese día de la semana. Hubo un aviso: `ALTA DEMANDA: NANGARITZA cerro 2026-08-29 con 4 emergencias (P90 3.0)`. Quito, con 2480, quedó debajo de su límite (2870.2). Muestra también un problema conocido del proyecto: en un cantón tan chico, una emergencia más ya cuenta como alta demanda. Está en [`consumidor.py`](../semana-07-sesion-01/proyecto/procesamiento/consumidor.py).

## Al terminar

Apaga Redpanda desde `starter/`:

```
docker compose down
```

Este broker no tiene volumen: al apagarlo se pierden los tópicos y los mensajes que produjiste. Para el laboratorio integrador de la Semana 7 no los necesitas; si tu proyecto usa streaming, lo vuelves a levantar con `docker compose up -d` y tu productor genera los eventos otra vez.

## Antes de la próxima sesión

Ya decidiste si tu proyecto necesita streaming, y produjiste/consumiste tu primer flujo de eventos.

Pregunta: llevas cuatro semanas construyendo piezas sueltas del pipeline de tu proyecto (contenedor, infraestructura, orquestación, calidad, warehouse, modelado, batch, streaming). ¿Qué falta para que todas esas piezas corran juntas, de principio a fin, sin que tengas que ejecutarlas una por una a mano?

Que cada pieza entregue exactamente el archivo o la tabla que la siguiente lee, y que algo las corra en orden: dependencias entre pasos, reintentos y un horario. Falta también convertir la limpieza del notebook en un script y escribir los comandos en un README, para que otra persona pueda repetir todo. Es el laboratorio integrador.
