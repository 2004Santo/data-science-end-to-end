# Imagen del servicio de prediccion. Se construye desde psets/proyecto/,
# porque necesita modelado/ ademas de servicio/:
#
#   python -m servicio.exportar_modelo          (deja modelo.joblib y modelo_version.txt)
#   docker build -f servicio/Dockerfile -t ecu911-servicio .
#   docker run -p 8000:8000 ecu911-servicio
#
# El modelo y su version van adentro: el contenedor no habla con MLflow.
FROM python:3.11-slim

WORKDIR /app
COPY servicio/requirements.txt servicio/requirements.txt
RUN pip install --no-cache-dir -r servicio/requirements.txt

COPY modelado/pipeline_proyecto.py modelado/pipeline_proyecto.py
COPY servicio/__init__.py servicio/api.py servicio/deriva.py servicio/
COPY servicio/modelo.joblib servicio/modelo_version.txt servicio/referencia_deriva.json servicio/

# El registro de predicciones queda en /app/monitoreo/; para conservarlo fuera
# del contenedor: docker run -v "$PWD/monitoreo:/app/monitoreo" ...
RUN mkdir -p monitoreo
EXPOSE 8000
CMD ["uvicorn", "servicio.api:app", "--host", "0.0.0.0", "--port", "8000"]
