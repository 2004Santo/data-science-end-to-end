# Alerta de alta demanda de emergencias del ECU 911 por cantón

Los picos de emergencias llegan sin aviso a los cantones del Ecuador, y el refuerzo de turnos empieza cuando el pico ya está ahí. Este proyecto le avisa al responsable operativo del ECU 911 con 3 días de anticipación: al cerrar el día t, el modelo estima la probabilidad de que las emergencias de un cantón en t+3 superen su percentil 90 histórico para ese día de la semana. La alerta es para revisión humana; el sistema no mueve personal ni unidades.

**Métrica de éxito:** reducir al menos 10% los días de alta demanda que ocurren sin haber sido anticipados, frente a un baseline estacional (el promedio de las últimas cuatro ocurrencias del mismo día de la semana). La propuesta del PSet 1 partía de un umbral de 0.70, a ajustar en validación; con un pico no anticipado valorado en 10 veces una falsa alarma, quedó en **0.1**. La comparación directa contra ese baseline estacional todavía no está hecha: los resultados de abajo comparan contra no tener alertas.

## Datos

| Fuente | Qué contiene | Cómo se obtiene | Dónde queda |
|---|---|---|---|
| Emergencias del ECU 911 | Una fila por incidente, desde julio de 2021, un archivo por mes | Pública, en el portal Datos Abiertos Ecuador. La descarga, la limpieza y el conteo por cantón y día los hace el pipeline del PSet 2, en Snowflake | No se guarda aquí |
| Muestra de la OBT del PSet 2 | 18 880 filas, una por cantón y día: conteos, rezagos, feriado y objetivo, del 1 de julio de 2021 a agosto de 2026, en 10 cantones de distinto tamaño | Exportada de `OBT.OBT_EMERGENCIAS_CANTON_DIA` | `data/processed/obt_emergencias_muestra.csv`, en la raíz del repositorio |
| Seis meses de muestra | 1840 filas: mayo de 2022 y de abril a agosto de 2026 | La ingesta de abajo, desde la muestra de la OBT | `psets/proyecto/data/raw/emergencias_diarias.csv` |

Los datos no están en el repositorio. Quien clone el fork necesita pedir `obt_emergencias_muestra.csv` (2 MB) o exportarla de la OBT, y dejarla en la ruta de la tabla. Desde ahí, los comandos de la siguiente sección regeneran todo lo demás.

## Cómo correr el pipeline de datos

Hace falta Docker y las librerías de `requirements.txt` de la raíz (Python 3.11). Los comandos parten de `psets/proyecto/`.

1. **Base de datos e imagen de la ingesta.** Levanta Postgres (puerto 5433 de la máquina) en la red `ecu911` y construye `ecu911-ingesta:1.0`.

   ```
   cd infra
   cp .env.example .env          # y cambia PG_PASSWORD
   docker compose up -d postgres
   docker compose build ingesta
   ```

2. **Ingesta.** Se puede correr directo o con Kestra; las dos dejan lo mismo en la tabla `emergencias_diarias`.

   - Directo, los seis meses de muestra: `docker compose run --rm ingesta`.
   - Con Kestra (el de [`laboratorios/semana-04-sesion-01`](../../laboratorios/semana-04-sesion-01/), en `localhost:8080`): crea el flow con `orquestacion/flow_proyecto.yml`. En el namespace `proyecto.ecu911`, sube `obt_emergencias_muestra.csv` en **Files** y guarda la clave del `.env` en **KV Store** con el nombre `PG_PASSWORD`. Después ejecuta el flow con un mes (`2026-08`) o lanza un backfill desde el trigger. Corre solo el día 10 de cada mes a las 6:00 y carga el mes anterior. Repetir un mes no duplica filas.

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

**Batch, no streaming.** La alerta sirve para armar turnos de dentro de 3 días y la fuente se publica una vez al mes: procesar en tiempo real no adelanta ninguna decisión. `procesamiento/productor.py` y `consumidor.py` muestran el mismo dato como evento, contra el Redpanda de [`laboratorios/semana-06-sesion-02`](../../laboratorios/semana-06-sesion-02/), pero no son parte de la cadena.

## Cómo entrenar y evaluar el modelo

Los notebooks están en `modelado/` y leen `data/processed/obt_emergencias_muestra.csv`. Todos importan la preparación y la división de `pipeline_proyecto.py`: entrenamiento antes del 1 de julio de 2025, prueba desde esa fecha. En orden:

| Notebook | Qué hace | Necesita MLflow |
|---|---|---|
| `explorar_proyecto.ipynb` | Exploración y hallazgos | No |
| `features_proyecto.ipynb` | Construye y justifica las features | No |
| `modelos_proyecto.ipynb` | Línea base, regresión logística y ensamblaje | No |
| `comparar_proyecto.ipynb` | Ensamblaje, red neuronal y LLM | No |
| `experimentos_proyecto.ipynb` | Registra las corridas en el experimento `ecu911-alta-demanda` | Sí, en el puerto 5050 |
| `validacion_proyecto.ipynb` | Validación cruzada temporal, costo del negocio y umbral | No |

## Modelo final

Gradient boosting (100 árboles, profundidad 3), corrida `25974711373b49809bf4d0f2df9654a5` de MLflow. En la prueba (julio de 2025 a agosto de 2026) tiene una precisión promedio de 0.1408, contra 0.0637 de la línea base.

Con el umbral de 0.1, el costo por cada 100 cantón-días baja de 63.68 (sin alertas) a 56.70, 11% menos. Anticipa 76 de los 270 días de alta demanda (28%) y da 464 falsas alarmas: unas 6 por cada acierto. Es una mejora modesta, y quien reciba las alertas tiene que saberlo.

La red neuronal quedó casi igual (0.1397) y la diferencia es menor que la variación entre períodos. Elegí el gradient boosting porque entrena más rápido y se puede explicar. El razonamiento está en `modelado/validacion_proyecto.ipynb`, y el registro y la promoción de versiones, en [`docs/despliegue.md`](docs/despliegue.md).

## Cómo correr el servicio

Todo desde `psets/proyecto/`, con el servidor de MLflow levantado (`MLFLOW_TRACKING_URI`, puerto 5050) y las librerías del curso (`requirements.txt` de la raíz). El detalle de la decisión (lote diario, servicio para quien pida predicciones) y del registro está en [`docs/despliegue.md`](docs/despliegue.md).

1. **Registrar y promover el modelo** (una vez, o cada vez que se reentrena):

   ```
   python -m servicio.registrar_modelo 100 3     # versión nueva de ecu911-alta-demanda (gradient boosting final)
   python -m servicio.promover 1                 # alias produccion en la versión 1
   ```

2. **Exportar la versión en producción**: deja `servicio/modelo.joblib` y `servicio/modelo_version.txt` (no se suben a git).

   ```
   python -m servicio.exportar_modelo
   ```

3. **Construir y levantar el contenedor** (la imagen lleva el modelo, su versión y la referencia de deriva; no necesita MLflow):

   ```
   docker build -f servicio/Dockerfile -t ecu911-servicio .
   docker run -p 8000:8000 ecu911-servicio
   ```

   Sin Docker: `uvicorn servicio.api:app --port 8000`. Documentación interactiva en `/docs`.

4. **Pedir una predicción.** Al cerrar el día t se manda, por cantón, la fecha t, si t+3 es feriado y los 29 conteos diarios de t-28 a t (Quito, 20 de diciembre de 2025):

   ```
   curl -X POST localhost:8000/predecir -H "Content-Type: application/json" \
     -d '{"cod_canton": "1701", "cod_provincia": "17", "fecha": "2025-12-20", "es_feriado_t3": false, "conteos": [2484.0, 2211.0, 1591.0, 1724.0, 1925.0, 1914.0, 2141.0, 2360.0, 2331.0, 1824.0, 1730.0, 2006.0, 2365.0, 2626.0, 2686.0, 2309.0, 1670.0, 1681.0, 1626.0, 1872.0, 1979.0, 2414.0, 2350.0, 1694.0, 1782.0, 2003.0, 1957.0, 2336.0, 2725.0]}'
   ```

   Respuesta del contenedor (versión 1):

   ```json
   {"id_prediccion": "6a137a2ce3e144a6a8d99f9575db67cc", "cod_canton": "1701", "fecha_objetivo": "2025-12-23",
    "probabilidad_alta_demanda": 0.0668, "alerta": false, "umbral": 0.1, "version_modelo": "1"}
   ```

   Una consulta con 3 conteos en vez de 29 recibe `422` (`"List should have at least 29 items after validation, not 3"`) y no llega al modelo. `/salud` responde `{"estado": "ok", "modelo_cargado": true, "version_modelo": "1"}`; `/metricas`, las peticiones, los errores 422 y 5xx y la latencia p50/p95; `/deriva`, el PSI de la ventana actual y si hay alerta.

5. **Pruebas** (las mismas que corre GitHub Actions): desde la raíz del fork, `pytest psets/proyecto -v` (pipeline y servicio, sin datos ni modelo real).

## Monitoreo

```
python -m monitoreo.simular_produccion    # el período de prueba, día a día, contra el servicio -> monitoreo/predicciones.jsonl
python -m monitoreo.desempeno             # une el registro con la verdad: costo, recall y AP por mes y versión
```

La simulación de deriva y la elección del umbral están en `monitoreo/deriva_proyecto.ipynb` (escribe `servicio/referencia_deriva.json`). Las métricas, sus umbrales y los resultados: [`docs/monitoreo.md`](docs/monitoreo.md). Cuándo se ajusta o se retira el modelo: [`docs/criterio_retirada.md`](docs/criterio_retirada.md). Las diapositivas de resultados (`docs/resultados_tecnico.pdf` y `docs/resultados_ejecutivo.pdf`) se regeneran con `python docs/generar_diapositivas.py`.
