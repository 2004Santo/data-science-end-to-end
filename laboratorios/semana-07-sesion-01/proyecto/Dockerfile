# Imagen de la ingesta del proyecto: alta demanda de emergencias del ECU 911
# por canton. Es la que corre Kestra (orquestacion/flow_proyecto.yml).
#
#   docker build -t ecu911-ingesta:1.0 .
#
# Los datos no van adentro: la fuente entra con un volumen (o como archivo del
# namespace, en Kestra) y el resultado queda en Postgres.
FROM python:3.11-slim

WORKDIR /app

# Dependencias antes que codigo: un cambio en ingesta.py no reinstala pandas.
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY ingesta/ingesta.py .

# Por defecto, los seis meses de muestra con los que trabaja el proyecto. Para
# otro mes: docker run ... ecu911-ingesta:1.0 python ingesta.py --mes 2026-03
CMD ["python", "ingesta.py", "--mes", "2022-05", "2026-04", "2026-05", "2026-06", "2026-07", "2026-08"]
