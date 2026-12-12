# Semana 4, Sesión 1: Orquestación del pipeline de ingesta

> Objetivo de la sesión: convertir el script de ingesta de tu proyecto, que hasta ahora ejecutas a mano, en un pipeline programado con reintentos y backfill.

**Lectura previa de esta sesión:** ["Data Pipeline Orchestration"](https://towardsdatascience.com/data-pipeline-orchestration-9887e1b5eb7a/), Towards Data Science.

**Referencia de esta sesión:** [Data Engineering Zoomcamp, Módulo 2 (DataTalksClub)](https://github.com/DataTalksClub/data-engineering-zoomcamp/blob/main/02-workflow-orchestration/README.md). Este curso usa Kestra, el mismo orquestador que enseña la edición vigente de ese módulo.

## Requisitos antes de esta sesión

1. **Docker**, el mismo de las sesiones pasadas. Si trabajas en el Codespace, ábrelo para esta sesión con una máquina de 4 núcleos ("Change machine type"): Kestra y su Postgres necesitan más memoria que los laboratorios anteriores.
2. Levanta Kestra localmente antes de la sesión, con el `docker-compose.yml` de [`starter/docker-compose.yml`](./starter/docker-compose.yml):
   ```
   docker compose up -d
   ```
   Abre `localhost:8080` en el navegador (en el Codespace, desde la pestaña **Ports** de VS Code, puerto 8080): deberías ver la pantalla de inicio de sesión de Kestra. Entra con el usuario `admin@kestra.io` y la contraseña `Admin1234`, definidos en el mismo `docker-compose.yml`. Si es la primera vez que arranca, puede tardar 20-30 segundos en quedar lista.

Este `docker-compose.yml` es una versión simplificada del oficial de Kestra: quita el `healthcheck` de Postgres (fuera del vocabulario de Docker Compose de este curso) porque el reintento de conexión, igual que en la Sesión 2 de la semana pasada, se resuelve del lado de cada flow, no de Docker.

## Antes de empezar

A partir de la lectura previa:

**Según el artículo, ¿qué diferencia hay entre encadenar scripts con un cron job y usar una herramienta de orquestación?**

Un cron solo dispara un comando a una hora. No sabe si terminó bien ni si el paso anterior acabó. Un orquestador conoce el pipeline completo: qué tarea depende de cuál, cuántas veces reintentar, qué fecha procesa cada ejecución, y guarda los logs y el estado de cada una. Con cron, todo eso hay que programarlo a mano en cada script.

**¿Por qué un cron job, que solo dispara un comando a una hora fija, no resuelve por sí solo el problema de un pipeline que falla a mitad de camino?**

Porque no tiene memoria ni reacción. Si el paso 2 de 4 falla, cron no lo reintenta ni frena el paso 3 si está en otra línea, y no avisa. A la noche siguiente vuelve a correr todo como si nada, y el día perdido queda perdido hasta que alguien lo nota.

## Pregunta de apertura

Tu script de ingesta corre perfecto cuando tú lo ejecutas a las 10 de la mañana, mirando la pantalla. Si tiene que correr todos los días a las 3 de la madrugada, sin que nadie esté despierto para revisarlo, ¿qué cosas pueden salir mal que hoy nunca has visto fallar?

Que la fuente no responda justo a esa hora, que se caiga la red, que la base se esté reiniciando, que el archivo del día todavía no esté publicado, que la máquina esté apagada o se quede sin disco, que una clave haya vencido. También algo menos visible: que el script termine "bien" pero cargue cero filas, o cargue dos veces el mismo día. A las 10 de la mañana yo lo vuelvo a correr; a las 3 nadie lo hace.

## Ejercicio 1: la ingesta diaria de una fuente inestable

Carpeta: [`starter/ejercicio1/`](./starter/ejercicio1/). [`ingesta_inestable.py`](./starter/ejercicio1/ingesta_inestable.py) simula una fuente de datos que falla la mitad de las veces. [`flow_ingesta.yml`](./starter/ejercicio1/flow_ingesta.yml) ya lo corre dentro de Kestra, con una imagen `python:3.11-slim` y el script subido como archivo del namespace (`namespaceFiles`), pero tiene tres `TODO`. Súbelo y ejecútalo antes de tocar nada:

```
cd laboratorios/semana-04-sesion-01/starter/ejercicio1
bash ../subir_a_kestra.sh flow_ingesta.yml ingesta_inestable.py
```

Después, en Kestra (`localhost:8080`, sección Flows), abre `proyecto.ingesta` → `ingesta_diaria` y presiona "Execute" tres veces.

**Respuesta 1, antes de ver la solución:** después de presionar "Execute" tres veces, ¿tienes un flow o tres? ¿Una ejecución o tres? ¿Cuántas esperas que fallen?

Un flow y tres ejecuciones. El flow es la definición; cada "Execute" crea una ejecución con su estado y sus logs. Con una fuente que falla la mitad de las veces esperaba una o dos fallas. Fallaron las tres: con 50% de probabilidad pasa una de cada ocho veces, y muestra por qué no se puede depender de un solo intento.

**Respuesta 2 (TODO 1):** ¿qué le agregarías al flow para que una falla de la fuente no dependa de que alguien lo vuelva a correr a mano?

Un bloque `retry` en la tarea: hasta 3 intentos, con 10 segundos entre cada uno. Con 50% de falla, la probabilidad de fallar los tres baja a 12.5%. No la elimina.

**Respuesta 3 (TODO 3):** con el trigger agregado, si la ejecución de una noche agota sus reintentos y falla, ¿la ejecución programada de la noche siguiente también falla, o corre normal?

Corre normal. Cada ejecución es independiente: el trigger crea la siguiente a su hora aunque la anterior haya fallado. La noche perdida queda en `FAILED`, y se recupera con un backfill o con "Replay".

**Lo que confirmó la ejecución, TODO por TODO:**

- Sin resolver: 3 ejecuciones, 3 fallas, con 1 intento cada una.
- TODO 1: con `retry`, en 4 ejecuciones vi los tres casos posibles: una pasó en el primer intento, una falló y pasó en el segundo, y dos agotaron los 3 intentos. El retry reduce las fallas, no las quita.
- TODO 2: en una ejecución manual el log dice `Ingesta para la fecha 2026-12-12T01:33:22Z`: como no hay trigger, usa `execution.startDate`.
- TODO 3: el backfill del 8 al 10 de diciembre creó 3 ejecuciones, y cada una imprimió su propia fecha (`2026-12-08T06:00:00-05:00`, el 9 y el 10), no la de hoy. La del 10 necesitó dos intentos.

Lo que no esperaba: Kestra lee el cron en UTC. `0 6 * * *` sin más habría corrido a la 1 de la mañana en Ecuador, así que agregué `timezone: America/Guayaquil`.

## Durante el ConcepTest

**Tu voto, antes de discutir en pareja** (A, B, C o D):

Sin letra: las opciones se proyectaron en clase y no están en este README. En palabras: el retry resuelve una falla pasajera dentro de una ejecución; el backfill recupera fechas que ya se perdieron. Uno no reemplaza al otro.

**Tu razonamiento:**

En el Ejercicio 1, dos ejecuciones agotaron los 3 intentos. Subir los intentos solo ayuda si la fuente vuelve pronto. Si estuvo caída todo el día, lo que hace falta es volver a correr esa fecha cuando regrese, y para eso el script tiene que recibir la fecha y no asumir que es hoy.

**Después de discutir en pareja, ¿cambiaste de voto? ¿Por qué?**

No tengo anotada una discusión en pareja. Cambiaría de posición si una ejecución fallida bloqueara a las siguientes, y en Kestra no ocurre.

## Ejercicio 2: la ingesta semanal de una estación de clima

Solo o en pareja. Carpeta: [`starter/ejercicio2/`](./starter/ejercicio2/). [`ingesta_clima.py`](./starter/ejercicio2/ingesta_clima.py) falla 3 de cada 10 veces y recibe como argumento la fecha que está registrando. Completa los TODO 1 a 4 de [`flow_clima.yml`](./starter/ejercicio2/flow_clima.yml) con el mismo patrón del Ejercicio 1, súbelo y ejecútalo:

```
cd laboratorios/semana-04-sesion-01/starter/ejercicio2
bash ../subir_a_kestra.sh flow_clima.yml ingesta_clima.py
```

**TODO 5:** recupera los tres últimos lunes con un backfill. En Kestra, abre el flow, ve a la pestaña **Triggers** y usa la opción de backfill del trigger de los lunes, con un rango de fechas que cubra los tres lunes anteriores a hoy.

`comprobar.py` lee el flow tal como quedó en Kestra y las ejecuciones del backfill:

```
python3 comprobar.py
```

**Respuesta 1:** en los logs de una ejecución del backfill, ¿qué fecha recibió `ingesta_clima.py`: la de hoy, o la del lunes que se estaba recuperando? ¿Qué pasaría si el script usara la fecha de hoy?

La del lunes que se estaba recuperando: `Lecturas de clima registradas para 2026-11-23T07:00:00-05:00`, y lo mismo para el 30 de noviembre y el 7 de diciembre. Si usara la fecha de hoy, las tres ejecuciones registrarían el 11 de diciembre: tres copias de un día, y los tres lunes seguirían vacíos, sin ningún error.

**Respuesta 2:** ¿alguna ejecución del backfill necesitó más de un intento? ¿Dónde lo ves en Kestra?

Sí, dos de las tres: el 30 de noviembre y el 7 de diciembre fallaron dos veces y pasaron en el tercer intento. El 23 de noviembre pasó en el primero. Se ve al abrir la ejecución, en la pestaña Gantt o Logs, donde la tarea `registrar_clima` muestra sus intentos (`attempts`): `FAILED`, `FAILED`, `SUCCESS`.

**Si terminas antes:** si la estación estuvo caída dos semanas seguidas, ¿subirías `maxAttempts` a 50, o harías un backfill cuando vuelva? ¿Qué problema resuelve cada uno?

Un backfill. Cincuenta intentos con 5 segundos de espera se acaban en unos cuatro minutos y la estación seguiría caída, y si la espera fuera más larga, la ejecución quedaría ocupando recursos dos semanas. El retry es para fallas de segundos o minutos dentro de una ejecución; el backfill, para fechas que ya pasaron.

## Ejercicio 3: el flow de tu propio proyecto

Usa el mismo patrón de los Ejercicios 1 y 2, aplicado a la ingesta de tu proyecto. En vez de `python:3.11-slim` y un archivo del namespace, el flow corre la imagen de Docker que construiste en la Semana 3, Sesión 1: ahí ya están tu script y sus dependencias. Parte de la plantilla [`plantilla-flow/flow_proyecto.yml`](./plantilla-flow/flow_proyecto.yml): cópiala a `psets/proyecto/orquestacion/` y complétala ahí.

### Paso 1: el task que corre tu imagen (5 minutos)

Confirma con `docker images` que la imagen de tu proyecto existe en tu máquina (si no, vuelve a construirla con `docker build -t <nombre>:<tag> .`). Completa `id`, `namespace`, `containerImage` con el nombre y el tag de tu imagen, y el comando que corre tu script con la ruta completa de su `WORKDIR` (por ejemplo, `python /app/ingesta.py`): Kestra corre los comandos en su propia carpeta de trabajo, no en la de tu imagen. `pullPolicy: NEVER` le dice a Kestra que use la imagen local en vez de buscarla en Docker Hub.

`id: ingesta_emergencias`, `namespace: proyecto.ecu911`, imagen `ecu911-ingesta:1.0` con `pullPolicy: NEVER`, y el comando `python /app/ingesta.py`. El flow está en [`semana-07-sesion-01/proyecto/orquestacion/flow_proyecto.yml`](../semana-07-sesion-01/proyecto/orquestacion/flow_proyecto.yml). El contenedor se une a la red `ecu911`, donde está Postgres, y lee la clave del KV store de Kestra, no del archivo.

### Paso 2: decide el retry (5 minutos)

Piensa en tu fuente de datos: ¿es una API externa que a veces no responde? ¿un archivo que a veces todavía no está listo? Decide `maxAttempts` e `interval` según qué tan probable y qué tan larga es esa falla, y descomenta el bloque `retry`.

`maxAttempts: 3`, `interval: PT1M`. Lo que falla de forma pasajera es la conexión: la base reiniciándose o un corte de red, que se resuelven en minutos. El script ya espera unos 30 segundos por su cuenta, así que entre intentos dejo un minuto más. No subo los intentos para el caso de un mes que todavía no está publicado: eso puede tardar días y se resuelve con un backfill.

### Paso 3: agrega el trigger Schedule (6 minutos)

Descomenta el bloque `triggers` y elige una expresión cron con la frecuencia que tenga sentido para tu proyecto. No todos los proyectos necesitan correr todos los días.

`0 6 10 * *`, a las 6 de la mañana del día 10 de cada mes, hora de Ecuador. El ECU 911 publica un archivo por mes cuando el mes ya terminó, y el día 10 deja margen. Correr todos los días cargaría el mismo archivo treinta veces. Cada ejecución carga el mes anterior a su fecha.

Súbelo desde la raíz de tu fork con `bash laboratorios/semana-04-sesion-01/starter/subir_a_kestra.sh psets/proyecto/orquestacion/flow_proyecto.yml` (sin scripts: ya están en la imagen) y ejecútalo manualmente al menos una vez para confirmar que corre sin errores.

- Ejecución manual con `mes = 2022-05`: `SUCCESS`, 310 filas (10 cantones × 31 días).
- Backfill de cinco meses (abril a agosto de 2026): 5 ejecuciones en `SUCCESS`, cada una con el mes anterior a su fecha; la del 10 de mayo cargó abril. En total, 1840 filas. No cargué todo el histórico: para el laboratorio alcanza con seis meses de muestra.
- Falla forzada: detuve Postgres y lancé una ejecución. El primer intento falló después de 10 conexiones rechazadas; volví a levantar la base y el segundo intento cargó el mes. Intentos: `FAILED`, `SUCCESS`.

No encontré errores en el flow. Repetir un mes no duplica filas, porque la ingesta borra ese mes antes de insertarlo.

## Al terminar

Apaga Kestra desde `starter/`, para que no siga ocupando memoria mientras trabajas en otra cosa:

```
docker compose down
```

Sin `-v`: los volúmenes `datos_postgres` y `datos_kestra` se conservan, y con ellos tus flows y su historial de ejecuciones. El laboratorio integrador de la Semana 7 parte de tu flow; la próxima vez que corras `docker compose up -d` ahí sigue. Mientras Kestra esté apagado, el `Schedule` de tu flow no dispara: en una empresa, el orquestador corre en un servidor que no se apaga.

## Antes de la próxima sesión

Ya tienes tu pipeline de ingesta corriendo solo, todos los días o con la frecuencia que decidiste.

Pregunta: ¿cómo sabes si los datos que trajo son datos buenos, o datos con problemas que ningún error de ejecución te va a avisar?

No lo sé con solo mirar el orquestador: un flow en verde dice que el script terminó, no que los datos estén bien. Hay que revisarlos: filas esperadas por día, duplicados, faltantes, valores imposibles, tipos y fechas. En mi proyecto, por ejemplo, la ingesta cargó sin error una semana en la que Cuenca aparece con 0 emergencias.
