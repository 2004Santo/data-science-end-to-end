# [Nombre de tu proyecto]

> Este es el README de tu proyecto: reemplaza cada sección entre corchetes a medida que avanzas. Escríbelo para alguien que clona tu fork sin haber estado en clase y necesita entender qué hace el proyecto y correrlo, no como una nota para ti.

[Un párrafo: qué problema de negocio resuelve, para quién, y qué predice el modelo. Sale de tu propuesta del PSet 1, que está completa en `docs/`.]

**Métrica de éxito:** [la métrica de negocio y el umbral de decisión del PSet 1]

## Datos

| Fuente | Qué contiene | Cómo se obtiene | Dónde queda |
|---|---|---|---|
| [nombre de la fuente] | [qué filas y columnas trae, desde qué fecha] | [la URL, la API o el procedimiento exacto] | `data/raw/[archivo]` |

Los datos no están en el repositorio. Para regenerarlos desde cero: [los comandos, en orden]. Se completa con el PSet 1.

## Cómo correr el pipeline de datos

[Los comandos, en orden y desde qué carpeta, para ir de la fuente al warehouse: levantar la infraestructura, construir la imagen, subir el flow a Kestra, limpiar, cargar y correr dbt. Cada paso dice qué archivo deja y dónde. Se completa con el PSet 2.]

## Cómo entrenar y evaluar el modelo

[Qué notebook corre cada etapa del modelado, en qué orden, y qué necesita levantado (MLflow). Se completa con el PSet 3.]

## Modelo final

[El modelo elegido, su `run_id` en MLflow y la métrica que lo sostiene. El razonamiento completo está en `docs/decision_modelo.md`. Se completa con el PSet 3.]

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
