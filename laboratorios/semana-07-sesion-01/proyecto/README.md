# Pipeline de datos del proyecto: emergencias del ECU 911 por cantón

La cadena completa del Laboratorio Integrador I, con lo que produjo el Ejercicio 3 de las semanas 3 a 6: contenedor, base de datos, orquestación, calidad, warehouse, dbt, Spark y streaming. Los resultados de cada etapa están en el [README del laboratorio](../README.md).

## Datos

| Fuente | Qué contiene | Cómo se obtiene | Dónde queda |
|---|---|---|---|
| Emergencias del ECU 911 | Una fila por incidente, desde julio de 2021, un archivo por mes | Pública, en el portal Datos Abiertos Ecuador. La descarga, la limpieza y el conteo por cantón y día los hace el pipeline del PSet 2, en Snowflake | No se guarda aquí |
| Muestra de la OBT del PSet 2 | 18 880 filas, una por cantón y día: conteos, rezagos, feriado y objetivo, del 1 de julio de 2021 a agosto de 2026, en 10 cantones de distinto tamaño | Exportada de `OBT.OBT_EMERGENCIAS_CANTON_DIA` | `data/processed/obt_emergencias_muestra.csv`, en la raíz del repositorio |
| Seis meses de muestra | 1840 filas: mayo de 2022 y de abril a agosto de 2026 | La ingesta de abajo, desde la muestra de la OBT | `data/raw/emergencias_diarias.csv`, en esta carpeta |

Los datos no están en el repositorio. Quien clone el fork necesita pedir `obt_emergencias_muestra.csv` (2 MB) o exportarla de la OBT, y dejarla en la ruta de la tabla. Desde ahí, los comandos de la siguiente sección regeneran todo lo demás.

## Cómo correr el pipeline de datos

Hace falta Docker y las librerías de `requirements.txt` de la raíz (Python 3.11). Los comandos parten de esta carpeta, `laboratorios/semana-07-sesion-01/proyecto/`.

1. **Base de datos e imagen de la ingesta.** Levanta Postgres (puerto 5433 de la máquina) en la red `ecu911` y construye `ecu911-ingesta:1.0`.

   ```
   cd infra
   cp .env.example .env          # y cambia PG_PASSWORD
   docker compose up -d postgres
   docker compose build ingesta
   ```

2. **Ingesta.** Se puede correr directo o con Kestra; las dos dejan lo mismo en la tabla `emergencias_diarias`.

   - Directo, los seis meses de muestra: `docker compose run --rm ingesta`.
   - Con Kestra (el de [`laboratorios/semana-04-sesion-01`](../../semana-04-sesion-01/), en `localhost:8080`): crea el flow con `orquestacion/flow_proyecto.yml`. En el namespace `proyecto.ecu911`, sube `obt_emergencias_muestra.csv` en **Files** y guarda la clave del `.env` en **KV Store** con el nombre `PG_PASSWORD`. Después ejecuta el flow con un mes (`2026-08`) o lanza un backfill desde el trigger. Corre solo el día 10 de cada mes a las 6:00 y carga el mes anterior. Repetir un mes no duplica filas.

3. **Exportar lo acumulado** a `data/raw/emergencias_diarias.csv`:

   ```
   docker compose run --rm ingesta python ingesta.py --exportar /datos/raw/emergencias_diarias.csv
   cd ..
   ```

4. **Limpiar**: deja `data/processed/emergencias_limpias.csv`. Las decisiones están en `calidad/diagnostico_proyecto.ipynb`.

   ```
   cd calidad && python limpiar.py && cd ..
   ```

5. **Cargar el warehouse y correr dbt**: deja `warehouse/ecu911.duckdb`, con `raw_emergencias` y los modelos.

   ```
   cd warehouse && python construir_warehouse.py
   cd dbt && dbt run --profiles-dir . && dbt test --profiles-dir .
   cd ../..
   ```

6. **Job de Spark** (necesita Java): repite la agregación del mart y la compara contra pandas. Deja `procesamiento/resultado_demanda_por_dia/`.

   ```
   cd procesamiento && python job_spark.py && cd ..
   ```

Para apagar la base: `cd infra && docker compose down` (con `-v` se borran también los datos).

**Batch, no streaming.** La alerta sirve para armar turnos de dentro de 3 días y la fuente se publica una vez al mes: procesar en tiempo real no adelanta ninguna decisión. `procesamiento/productor.py` y `consumidor.py` muestran el mismo dato como evento, contra el Redpanda de [`laboratorios/semana-06-sesion-02`](../../semana-06-sesion-02/), pero no son parte de la cadena.
