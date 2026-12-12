# Semana 5, Sesión 2: Modelado analítico (analytics engineering)

> Objetivo de la sesión: construir un modelo de datos en capas (staging, intermedia, marts) con pruebas y documentación para los datos de tu proyecto.

**Lectura previa de esta sesión:** ["What is analytics engineering?"](https://www.getdbt.com/blog/what-is-analytics-engineering), dbt Labs.

**Referencia de esta sesión:** [dbt, documentación oficial](https://docs.getdbt.com/docs/introduction). Este laboratorio usa `dbt-duckdb`, el adaptador que conecta dbt al mismo warehouse de DuckDB que construiste la sesión pasada: dbt corre igual de local que DuckDB, sin ningún servicio ni cuenta adicional.

## Requisitos antes de esta sesión

1. **El warehouse de DuckDB de la Sesión 1**, con los datos de tu proyecto ya cargados (el archivo `.duckdb` del Ejercicio 3 de la sesión pasada).
2. **dbt con el adaptador de DuckDB:** ya viene en el Codespace. En tu laptop, instálalo con `pip install -r requirements.txt` desde la raíz del repositorio. Verifica con:
   ```
   dbt --version
   ```
   Deberías ver `duckdb` listado en la sección de plugins.

## Antes de empezar

A partir de la lectura previa:

**Según el artículo, ¿qué hace un analytics engineer que no hace ni un ingeniero de datos puro ni un analista puro?**

Toma los datos que ya están en el warehouse y los deja listos para que otros respondan sus propias preguntas: los transforma, los prueba, los documenta y los despliega. El ingeniero de datos construye la infraestructura y las cargas; el analista hace el análisis. El analytics engineer aplica al SQL prácticas de software, como control de versiones e integración continua.

**El artículo describe el flujo de trabajo de dbt (escribir SQL, dbt lo convierte en tablas o vistas). ¿Qué gana ese SQL por vivir dentro de un proyecto de dbt en vez de pegarse directo en una consola de SQL?**

Queda versionado en git, se puede revisar y volver atrás. Cada modelo usa a otros con `ref()`, así que dbt sabe en qué orden construirlos. Tiene pruebas que avisan si algo se rompe, documentación junto al código, y se reconstruye con un comando. El SQL pegado en una consola desaparece al cerrarla.

## Pregunta de apertura

Imagina un solo archivo SQL de 200 líneas: limpia los datos crudos, calcula columnas de negocio, une varias tablas y agrega el resultado final, todo en una sola consulta con subconsultas anidadas. Funciona. ¿Por qué no dejarlo así?

Porque cuando el número sale mal no hay dónde mirar: no se puede probar un paso intermedio ni reutilizarlo. Un cambio en la limpieza puede romper la agregación sin que se note, dos personas no pueden trabajar en ella a la vez, y quien necesite la mitad de la lógica la va a copiar.

## Ejercicio 1: pedidos por ciudad, en tres capas

Carpeta: [`starter/ejercicio1/`](./starter/ejercicio1/), un proyecto de dbt completo sobre las mismas tablas de la Sesión 1. Ya corre de principio a fin, pero cada capa tiene un `TODO`: staging con `select *`, sin prueba sobre `stg_pedidos`, un modelo intermedio que lee las tablas crudas por su nombre, y un mart sin agregar. Córrelo una vez antes de tocar nada:

```
cd laboratorios/semana-05-sesion-02/starter/ejercicio1
python3 cargar_raw.py
dbt run --profiles-dir .
dbt test --profiles-dir .
```

**Respuesta 1 (TODO 1), antes de ver la solución:** si `stg_pedidos` solo selecciona columnas de `raw_pedidos`, sin ningún cálculo, ¿qué sentido tiene un modelo aparte en vez de consultar `raw_pedidos` directamente?

Es el único punto de contacto con la tabla cruda. Si mañana la fuente cambia el nombre de una columna, se corrige en `stg_pedidos` y el resto no se entera. También deja escrito qué columnas usa el proyecto y da un lugar donde poner las pruebas.

**Respuesta 2 (TODO 2):** ¿sobre qué columna de `stg_pedidos` pondrías la prueba `unique`? ¿Qué tendría que pasar en `pedidos.csv` para que falle?

Sobre `id_pedido`, que identifica cada pedido. Fallaría si `pedidos.csv` trajera el mismo `id_pedido` en dos filas, por ejemplo por una carga doble.

**Respuesta 3 (TODO 3):** mira el orden en que `dbt run` construyó los modelos. ¿Por qué `int_pedidos_con_cliente` salió primero, antes que los modelos de staging de los que depende? ¿Qué cambia con `ref()`?

Porque dbt no lee SQL buscando dependencias: las saca de `ref()`. El modelo intermedio leía `raw_pedidos` y `raw_clientes` por su nombre, así que para dbt no dependía de nadie, y lo construyó primero por orden alfabético. Con `ref()`, dbt lo pone después de los dos modelos de staging.

**Respuesta 4 (TODO 4):** si mañana cambias cómo se calcula `monto_total` en el modelo intermedio, ¿tienes que tocar también el mart?

No, si el nombre de la columna sigue igual. El mart solo suma `monto_total`, y al correr `dbt run` toma el cálculo nuevo. Para eso se separa en capas.

**Lo que confirmó la salida, TODO por TODO:**

Antes del TODO 3: `int_pedidos_con_cliente`, `stg_clientes`, `stg_pedidos`, `marts_ventas_por_ciudad`. Después: `stg_clientes`, `stg_pedidos`, `int_pedidos_con_cliente`, `marts_ventas_por_ciudad`.

- TODO 1 y 2: `stg_pedidos` con sus 6 columnas, y las pruebas suben de 2 a 4, todas en `PASS`.
- TODO 4: el mart pasa de 10 filas a 3: Quito 2324.5 (5 pedidos), Guayaquil 994.5 (3) y Cuenca 126.0 (2), los mismos montos de la Sesión 1.

Lo que no esperaba: con el orden equivocado, `dbt run` no daba ningún error. Funcionaba solo porque las tablas crudas ya existían.

## Durante el ConcepTest

**Tu voto, antes de discutir en pareja** (A, B, C o D):

Sin letra: las opciones se proyectaron en clase y no están en este README. En palabras: cada capa tiene una responsabilidad, y una regla de negocio se escribe una sola vez, en la capa que le corresponde.

**Tu razonamiento:**

Staging limpia y nombra, intermedia combina y calcula, marts responde una pregunta. Si la corrección de un dato se hiciera en el mart, los otros modelos que usan la misma tabla seguirían con el error. En el Ejercicio 2 corregir `stg_ventas` arregló todo lo que viene después.

**Después de discutir en pareja, ¿cambiaste de voto? ¿Por qué?**

No tengo anotada una discusión en pareja. Cambiaría de posición en un proyecto con una sola consulta que nadie más usa: ahí tres capas son más trabajo que beneficio.

## Ejercicio 2: ventas por categoría, en tres capas

Solo o en pareja. Carpeta: [`starter/ejercicio2/`](./starter/ejercicio2/), las ventas y productos de la Sesión 1 (con una diferencia en `ventas.csv` que vas a encontrar con una prueba). Son las mismas cuatro capas del Ejercicio 1 (TODO 1 a 4), más uno nuevo (TODO 5). Después de cada cambio, corre:

```
python3 cargar_raw.py
dbt run --profiles-dir .
dbt test --profiles-dir .
python3 comprobar.py
```

`comprobar.py` imprime `OK` o `revisa` por cada TODO: complétalos hasta que todos digan `OK`.

**Respuesta 1:** ¿qué prueba falló primero, y qué fila de `ventas.csv` la hizo fallar?

`unique_stg_ventas_id_venta`, con `Got 1 result, configured to fail if != 0`. La causa es la venta 4 (`4,P1,2026-04-02,5`), que está dos veces en `ventas.csv` con todas sus columnas iguales.

**Respuesta 2 (TODO 5):** corregiste la causa en `stg_ventas`, no en `ventas.csv`. ¿Por qué ahí y no en el archivo, si el archivo es el que está mal?

Porque el archivo es la evidencia de lo que llegó. Si lo edito a mano, la próxima carga lo trae otra vez con el duplicado, y nadie sabrá que hubo una corrección. En `stg_ventas`, el `select distinct` queda escrito, versionado y se aplica en cada corrida. `raw_ventas` conserva sus 13 filas y `stg_ventas` queda con 12.

**Si terminas antes:** sin el TODO 5, ¿cuánto daba el monto de papelería en el mart, y cuánto da después? ¿Qué habría pasado con ese número si nadie hubiera escrito la prueba?

Daba 122.0 y después da 109.5. La diferencia son los 12.5 de la venta repetida (5 cuadernos a 2.50). Sin la prueba, el reporte habría mostrado 11% de más en papelería, sin ningún error.

## Ejercicio 3: modela en capas los datos de tu propio proyecto

Usa el mismo patrón de los Ejercicios 1 y 2 (staging, intermedia, marts), aplicado a la tabla que cargaste a tu warehouse en la Sesión 1. Parte de la plantilla [`plantilla-dbt/`](./plantilla-dbt/), que trae los `TODO` marcados en cada archivo en vez del proyecto en blanco: copia la carpeta completa a `psets/proyecto/warehouse/dbt/` y trabaja ahí, al lado del `.duckdb` de la Sesión 1.

### Paso 1: staging (7 minutos)

Renombra `models/staging/stg_TODO.sql` a `stg_<tu_tabla>.sql`, selecciona las columnas de tu tabla cruda, y agrega al menos una prueba (`unique` o `not_null`) en `schema.yml` sobre la columna que identifica cada fila.

[`stg_emergencias`](../semana-07-sesion-01/proyecto/warehouse/dbt/models/staging/stg_emergencias.sql), una fila por cantón y día, y `stg_cantones`, una por cantón. Las pruebas: `unique` y `not_null` sobre `id_canton_dia` (el código del cantón y la fecha), que falla si un mes se carga dos veces; `unique` y `not_null` sobre `stg_cantones.cod_canton`; y `relationships` entre las dos, para que ningún día quede sin su cantón.

### Paso 2: intermedia y marts (13 minutos)

Renombra y completa `models/intermedia/int_TODO.sql` con una transformación o combinación de tablas de staging (usando `{{ ref(...) }}`), y `models/marts/marts_TODO.sql` con la agregación final que responda una pregunta real de tu proyecto.

- `int_demanda_relativa`: une los días con su cantón y divide las emergencias de cada día para el promedio de ese cantón. Deja afuera los días sin registro.
- `marts_demanda_por_dia_semana`: promedio diario y demanda relativa por cantón y día de la semana. Responde qué día se concentra la demanda en cada cantón, que es lo que hoy usaría un responsable para armar turnos sin un modelo. El domingo es el día más cargado en 8 de los 10 cantones (en promedio, 37% sobre lo normal); en Quito y Cuenca es el sábado.

Corre y prueba tu proyecto:

```
dbt run --profiles-dir .
dbt test --profiles-dir .
```

`dbt run`: 4 modelos, `PASS=4 ERROR=0`, en orden (los dos de staging, la intermedia, el mart). `dbt test`: `PASS=7`, ninguna falló. El mart tiene 70 filas: 10 cantones por 7 días.

## Antes de la próxima sesión

Ya tienes tus datos organizados en capas, con pruebas que fallan si algo se rompe.

Pregunta: todo lo que hiciste hasta ahora (warehouse, capas, pruebas) asume que tus datos caben enteros en la memoria de tu computadora. ¿Qué pasa el día en que el historial completo de tu proyecto ya no cabe?

Deja de funcionar: el proceso se queda sin memoria o se vuelve muy lento. Las salidas son leer por partes, usar un motor que trabaje desde el disco (DuckDB lo hace) o repartir el trabajo entre núcleos o máquinas, como Spark. Lo bueno de las capas es que la lógica ya está separada y se puede mover una parte sin reescribir todo.
