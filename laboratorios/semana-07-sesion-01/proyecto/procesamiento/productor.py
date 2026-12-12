"""Productor: publica el conteo de cierre de dia de cada canton en Redpanda.

    cd laboratorios/semana-07-sesion-01/proyecto/procesamiento && python productor.py

El proyecto usa batch (la razon esta en el README del proyecto). Este par
productor/consumidor muestra como se veria el mismo dato como evento: un
mensaje por canton al cerrar el dia. Los conteos son los reales del 29 y 30
de agosto de 2026.
"""

import json
import time

from kafka import KafkaProducer

TOPICO = "ecu911.cierre_diario"


def serializar_evento(evento):
    return json.dumps(evento).encode("utf-8")


eventos = [
    {"cod_canton": "0101", "canton": "CUENCA", "fecha": "2026-08-29", "n_emergencias": 580},
    {"cod_canton": "1701", "canton": "QUITO", "fecha": "2026-08-29", "n_emergencias": 2480},
    {"cod_canton": "1903", "canton": "NANGARITZA", "fecha": "2026-08-29", "n_emergencias": 4},
    {"cod_canton": "0101", "canton": "CUENCA", "fecha": "2026-08-30", "n_emergencias": 477},
    {"cod_canton": "1701", "canton": "QUITO", "fecha": "2026-08-30", "n_emergencias": 2232},
    {"cod_canton": "1903", "canton": "NANGARITZA", "fecha": "2026-08-30", "n_emergencias": 1},
]

productor = KafkaProducer(bootstrap_servers="localhost:9092", value_serializer=serializar_evento)
for evento in eventos:
    productor.send(TOPICO, value=evento)
    print(f"Publicado: {evento}")
    time.sleep(0.5)

productor.flush()
productor.close()
print("Productor terminado")
