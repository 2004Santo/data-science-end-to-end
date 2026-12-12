"""Consumidor: lee los cierres de dia y avisa cuando un canton supera su P90.

    cd laboratorios/semana-07-sesion-01/proyecto/procesamiento && python consumidor.py

Espera 10 segundos sin eventos nuevos y termina.
"""

import datetime
import json

from kafka import KafkaConsumer

TOPICO = "ecu911.cierre_diario"

# P90 de cada canton para el dia de la semana (6 = sabado, 7 = domingo),
# calculado con el periodo de entrenamiento del modelo (antes de julio de 2025).
P90 = {
    ("0101", 6): 667.0, ("0101", 7): 584.4,
    ("1701", 6): 2870.2, ("1701", 7): 2588.0,
    ("1903", 6): 3.0, ("1903", 7): 5.0,
}


def deserializar_evento(datos):
    return json.loads(datos.decode("utf-8"))


consumidor = KafkaConsumer(
    TOPICO,
    bootstrap_servers="localhost:9092",
    value_deserializer=deserializar_evento,
    auto_offset_reset="earliest",
    consumer_timeout_ms=10000,
)

recibidos = 0
avisos = 0
for mensaje in consumidor:
    evento = mensaje.value
    recibidos += 1
    dia_semana = datetime.date.fromisoformat(evento["fecha"]).isoweekday()
    limite = P90.get((evento["cod_canton"], dia_semana))
    print(f"Consumido: {evento}")
    if limite is not None and evento["n_emergencias"] > limite:
        avisos += 1
        print(f"ALTA DEMANDA: {evento['canton']} cerro {evento['fecha']} con "
              f"{evento['n_emergencias']} emergencias (P90 {limite})")

consumidor.close()
print(f"Eventos recibidos: {recibidos} | avisos de alta demanda: {avisos}")
