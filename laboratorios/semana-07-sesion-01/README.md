# Semana 7, Sesión 1: Laboratorio Integrador I, pipeline de datos de un proyecto de principio a fin

> Objetivo de la sesión: integrar contenedores, infraestructura como código, orquestación, warehouse y procesamiento batch/streaming en el pipeline de datos de tu proyecto propio, sin exposición nueva de conceptos.

**Sin lectura nueva esta sesión.** Aprovecha para revisar las lecturas y referencias de las Semanas 3 a 6, y para tener a mano los archivos que ya construiste en cada una.

Este laboratorio no tiene tres ejercicios con dificultad creciente, como los de las Semanas 3 a 6. Es una sola tarea: dejar corriendo, de principio a fin, el pipeline completo de tu propio proyecto, usando exactamente lo que ya construiste. La checklist de abajo es la guía y también la rúbrica de la sesión: cada etapa que confirmas correr y entregar el archivo correcto a la siguiente es una etapa lista.

## Antes de empezar: reúne lo que ya tienes

Antes de correr nada, confirma que los cinco archivos o carpetas que tu propio proyecto ya generó en semanas anteriores están en [`psets/proyecto/`](../../psets/README.md), cada uno en su carpeta:

1. El Dockerfile de tu proyecto (Semana 3, Sesión 1), en la raíz de `psets/proyecto/`.
2. El `docker-compose.yml` o `main.tf` de tu infraestructura (Semana 3, Sesión 2), en `infra/`.
3. El flow de Kestra de tu pipeline de ingesta (Semana 4, Sesión 1), en `orquestacion/`.
4. Tu notebook de diagnóstico de calidad (Semana 4, Sesión 2), en `calidad/`. Hoy, las decisiones de limpieza que documentaste ahí pasan a un script (`calidad/limpiar.py`), que deja el archivo limpio en `data/processed/`: esta etapa corre sola dentro del pipeline, y un pipeline no abre notebooks ni sabe en qué orden corriste sus celdas. El script lleva solo las líneas que limpian, sin las celdas que usaste para mirar los datos.
5. El script que carga tu archivo limpio a tu warehouse de DuckDB (Semana 5, Sesión 1) y tu proyecto de dbt (Semana 5, Sesión 2), en `warehouse/`, y tu job de Spark sobre el histórico (Semana 6, Sesión 1), en `procesamiento/`.

Si alguno quedó dentro de la carpeta de un laboratorio, muévelo con `git mv` a su carpeta de `psets/proyecto/`. Las etapas 1 y 2 (contenedor e infraestructura) vienen del PSet 1; de la 3 a la 8, lo que verificas hoy es lo que entregas en el PSet 2.

Si te falta alguno, ese es tu primer bloqueo: resuélvelo antes de seguir, no lo saltes. El pipeline completo depende de que cada pieza exista.

Si trabajas en el Codespace, ábrelo para esta sesión con una máquina de 4 núcleos ("Change machine type"): Kestra, tu base de datos y, si tu proyecto lo usa, Redpanda corren al mismo tiempo. Kestra queda en el puerto 8080 y pgAdmin en el 8085, así que pueden estar levantados juntos.

**Dónde están mis archivos.** La cadena que verifiqué está en [`proyecto/`](./proyecto/), dentro de esta carpeta y no en `psets/proyecto/`, para separar los laboratorios de los PSets, que hicimos en grupo. Los comandos para correrla de principio a fin están en [`proyecto/README.md`](./proyecto/README.md).

| Etapa | Archivos |
|---|---|
| 1. Contenedor | [`Dockerfile`](./proyecto/Dockerfile), [`requirements.txt`](./proyecto/requirements.txt), [`ingesta/ingesta.py`](./proyecto/ingesta/ingesta.py) |
| 2. Infraestructura | [`infra/docker-compose.yml`](./proyecto/infra/docker-compose.yml) |
| 3. Orquestación | [`orquestacion/flow_proyecto.yml`](./proyecto/orquestacion/flow_proyecto.yml) |
| 4. Calidad | [`calidad/diagnostico_proyecto.ipynb`](./proyecto/calidad/diagnostico_proyecto.ipynb), [`calidad/limpiar.py`](./proyecto/calidad/limpiar.py) |
| 5. Warehouse | [`warehouse/construir_warehouse.py`](./proyecto/warehouse/construir_warehouse.py) |
| 6. Modelado con dbt | [`warehouse/dbt/models/staging/schema.yml`](./proyecto/warehouse/dbt/models/staging/schema.yml), [`warehouse/dbt/models/intermedia/int_demanda_relativa.sql`](./proyecto/warehouse/dbt/models/intermedia/int_demanda_relativa.sql), [`warehouse/dbt/models/marts/marts_demanda_por_dia_semana.sql`](./proyecto/warehouse/dbt/models/marts/marts_demanda_por_dia_semana.sql) |
| 7. Batch | [`procesamiento/job_spark.py`](./proyecto/procesamiento/job_spark.py) |
| 8. Streaming | [`procesamiento/productor.py`](./proyecto/procesamiento/productor.py), [`procesamiento/consumidor.py`](./proyecto/procesamiento/consumidor.py) |

## La cadena y el criterio de "funciona de principio a fin"

Cada etapa debe entregar exactamente lo que la siguiente espera recibir, no una versión aproximada. Ese es el criterio que estás verificando en cada casilla: no "¿corre el comando sin error?", sino "¿el archivo o la tabla que produce esta etapa es el mismo que la siguiente etapa lee de verdad?".

| Etapa | Semana | Verifica que... |
|---|---|---|
| 1. Contenedor | 3, Sesión 1 | `docker build` construye tu imagen sin error, y `docker run` (con tu volumen) produce el mismo resultado que correr tu script directo con Python |
| 2. Infraestructura | 3, Sesión 2 | `docker compose up` (o `terraform apply`) levanta tu base y el contenedor de ingesta se conecta a ella sin cambiar ninguna credencial a mano |
| 3. Orquestación | 4, Sesión 1 | tu flow de Kestra ejecuta la ingesta contenedorizada de la Etapa 1 (mismo tag de imagen, no uno viejo) con el reintento y el horario que configuraste |
| 4. Calidad | 4, Sesión 2 | tu script de limpieza, escrito a partir de tu notebook de diagnóstico, corre con `python3` sobre el archivo real que tu pipeline orquestado acumuló, no sobre el dataset de ejemplo de esa sesión |
| 5. Warehouse | 5, Sesión 1 | tu warehouse de DuckDB carga el archivo YA LIMPIO de la Etapa 4, no el crudo de la Etapa 1 |
| 6. Modelado | 5, Sesión 2 | `dbt run` y `dbt test` conectan al mismo archivo `.duckdb` de la Etapa 5 (revisa la ruta en tu `profiles.yml`) |
| 7. Batch | 6, Sesión 1 | tu job de Spark lee el mismo histórico limpio, y su resultado coincide con el que ya conocías de dbt o de pandas |
| 8. Streaming (opcional) | 6, Sesión 2 | si tu proyecto lo justifica, tu productor y consumidor corren contra el broker real; si no lo justifica, documenta por qué no |

## Checklist de verificación, etapa por etapa

Marca cada casilla solo después de correr el comando real, no antes.

**Etapa 1, contenedor:**
- [x] `docker build -t <tu-imagen> .` termina sin error
- [x] `docker run` (con tu volumen si tu proyecto lee o escribe datos) produce el mismo resultado que correr el script sin Docker

_Respuesta: ¿coincidió el resultado del contenedor con el resultado sin Docker? Si no, ¿qué diferencia encontraste?_

Sí, exactamente. Corrí la ingesta de los seis meses de muestra en el contenedor y con Python directo, cada una contra una base vacía: 1840 filas en las dos, y los CSV exportados tienen el mismo MD5 (`303a03e544029e1e96224523e65112e5`).

**Etapa 2, infraestructura:**
- [x] `docker compose up -d` (o `terraform apply`) levanta tu base de datos sin error
- [x] el contenedor de ingesta de tu proyecto se conecta usando el nombre del servicio, no `localhost`

_Respuesta: ¿qué le pasó a tu ingesta en el primer intento de conexión, antes del reintento?_

Falló: `Postgres no acepta conexiones (intento 1/10), espero 3s.` El contenedor de la base ya había arrancado, pero Postgres se estaba inicializando. El segundo intento conectó. La ingesta usa el nombre del servicio, `postgres`, y las credenciales salen de `infra/.env`.

**Etapa 3, orquestación:**
- [x] tu flow de Kestra ejecuta sin error, con el tag de imagen actual de la Etapa 1
- [x] si forzaste una falla, el reintento configurado la resolvió

_Respuesta: si reconstruiste tu imagen de Docker después de crear el flow, ¿tuviste que actualizar algo en el flow para que usara la versión nueva?_

No. Reconstruí la imagen con el mismo tag, `ecu911-ingesta:1.0`, y como el flow usa `pullPolicy: NEVER`, la siguiente ejecución tomó la nueva sin cambiar nada. El riesgo es que el tag no dice qué versión corrió. Si el cambio altera el resultado, conviene subir el tag a 1.1 y actualizar el flow. La falla la forcé deteniendo Postgres: el primer intento quedó en `FAILED` y el segundo, con la base arriba, en `SUCCESS`.

**Etapa 4, calidad:**
- [x] cada decisión de limpieza de tu notebook de diagnóstico está en tu script de limpieza, y el script corre de principio a fin con `python3`, sin abrir el notebook
- [x] tu script de limpieza corre sobre el archivo real acumulado por tu pipeline orquestado, no sobre el dataset de ejemplo de esa sesión
- [x] el archivo limpio que produce es el que vas a cargar en la Etapa 5, con el mismo nombre y ruta que usa el script de esa etapa

_Respuesta: ¿cuántos duplicados o valores mal tipados encontraste esta vez, corriendo contra tu histórico ya acumulado?_

Sobre las 1840 filas que cargó Kestra (seis meses de muestra, no el histórico completo): 0 duplicados y 0 valores no numéricos, pero 11 días sin registro guardados como 0, 7 de Cuenca (3 al 9 de mayo de 2022) y 4 de La Concordia (27 de abril y 2 al 4 de mayo de 2026). `limpiar.py` los deja como faltantes y marcados. También conserva como texto los códigos de cantón, que como número pierden el cero inicial.

**Etapa 5, warehouse:**
- [x] tu script de carga apunta al archivo LIMPIO (Etapa 4), no al crudo
- [x] la cuenta de filas en el warehouse coincide con la cuenta de filas de tu archivo limpio

_Respuesta: ¿coincidieron las dos cuentas? Si no, ¿en qué paso se perdieron o se duplicaron filas?_

Sí: 1840 en `emergencias_limpias.csv` y 1840 en `raw_emergencias`. `construir_warehouse.py` compara las dos y se detiene si no coinciden. No se pierden filas en la limpieza, porque los días sin registro se marcan, no se borran.

**Etapa 6, modelado con dbt:**
- [x] `dbt debug --profiles-dir .` confirma la conexión al mismo archivo `.duckdb` de la Etapa 5
- [x] `dbt run --profiles-dir .` y `dbt test --profiles-dir .` terminan sin error

_Respuesta: ¿qué ruta tenía tu `profiles.yml`, y era relativa a la carpeta desde donde corriste el comando?_

`../ecu911.duckdb`, relativa a `warehouse/dbt/`, la carpeta desde donde corro dbt. El archivo queda en `warehouse/`, donde lo deja la Etapa 5. Si se corre dbt desde otra carpeta, DuckDB crea un archivo vacío en otro lugar y los modelos fallan porque no existe `raw_emergencias`. Resultado: `dbt debug` con conexión OK, `dbt run` `PASS=4` y `dbt test` `PASS=7`.

**Etapa 7, batch con Spark:**
- [x] tu job de Spark lee el mismo archivo limpio de la Etapa 4
- [x] el resultado agregado coincide con el que ya conocías de dbt o de pandas sobre el mismo dato

_Respuesta: ¿coincidió el número? Si no coincidió, ¿la diferencia viene de un archivo de entrada distinto, o de una transformación distinta?_

Coincidió: 842 933 emergencias en 70 grupos, con Spark, con pandas y en el mart de dbt. La diferencia máxima entre Spark y pandas es 4.4e-16, redondeo. Los tres leen el mismo archivo limpio y aplican la misma regla, excluir los días sin registro. Si uno leyera el crudo, el total sería 842 935 (las 2 emergencias de los días marcados) y los promedios de Cuenca bajarían.

**Etapa 8, streaming (opcional):**
- [x] si tu proyecto justifica reaccionar en tiempo real, tu productor y consumidor corren contra el broker de Redpanda de la Semana 6, Sesión 2
- [x] si tu proyecto no lo justifica, escribiste por qué no (repite el criterio de la Semana 6, Sesión 2: ¿la decisión pierde valor con datos de horas de antigüedad?)

_Respuesta:_

El proyecto usa batch. La decisión es reforzar turnos para dentro de 3 días, así que no pierde valor con datos de horas de antigüedad, y la fuente publica un archivo por mes: no hay un flujo que leer. La primera casilla la marqué porque igual corrí el productor y el consumidor contra Redpanda, con 6 eventos, para comprobar que funcionan; no forman parte de la cadena.

## Antes de la próxima sesión

La próxima sesión es repaso de medio semestre, dirigido por las preguntas que traigan ustedes. Antes de esa sesión: lee ["What Is a Data Contract?"](https://www.ibm.com/think/topics/data-contract) (IBM), y trae al menos una pregunta sin resolver de las Semanas 1 a 7, la que más te haya costado.
