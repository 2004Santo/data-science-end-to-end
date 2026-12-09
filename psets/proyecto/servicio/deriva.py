"""El monitor de deriva de datos del servicio (Semana 14).

Guarda las ultimas `ventana` predicciones y compara la distribucion de dos
features con la de entrenamiento (servicio/referencia_deriva.json, que
escribe monitoreo/deriva_proyecto.ipynb):

- n_emergencias, el conteo del dia t, en los deciles de entrenamiento;
- cod_provincia, la mezcla de cantones que llega: si un canton deja de
  mandar datos, o aparece uno que el modelo no vio, cambia.

La ventana por defecto es de 280 predicciones: 28 dias de los 10 cantones.
"""

import numpy as np

MINIMO = 0.0001


def proporciones_numericas(valores, cortes):
    """Proporcion de los valores en cada casilla; `cortes` son los limites
    interiores (9 cortes, 10 casillas abiertas en los extremos). Los None no
    cuentan."""
    validos = [valor for valor in valores if valor is not None]
    if not validos:
        return np.zeros(len(cortes) + 1)
    conteo, _ = np.histogram(validos, bins=[-np.inf] + list(cortes) + [np.inf])
    return conteo / len(validos)


def proporciones_categoricas(valores, categorias):
    """Proporcion de cada categoria, en el orden de `categorias`. Un valor
    desconocido cuenta en el total pero en ninguna casilla."""
    valores = list(valores)
    if not valores:
        return np.zeros(len(categorias))
    return np.array([valores.count(categoria) for categoria in categorias]) / len(valores)


def psi(referencia, actual):
    referencia = np.clip(np.asarray(referencia, dtype=float), MINIMO, None)
    actual = np.clip(np.asarray(actual, dtype=float), MINIMO, None)
    return float(np.sum((actual - referencia) * np.log(actual / referencia)))


class MonitorDeDeriva:
    def __init__(self, referencia, ventana=280, umbral=0.2):
        self.referencia = referencia
        self.ventana = ventana
        self.umbral = umbral
        self.conteos = []
        self.provincias = []

    def registrar(self, consulta):
        """Agrega una prediccion (un diccionario con n_emergencias y
        cod_provincia) y deja solo las ultimas `ventana`."""
        self.conteos = (self.conteos + [consulta.get("n_emergencias")])[-self.ventana:]
        self.provincias = (self.provincias + [consulta.get("cod_provincia")])[-self.ventana:]

    def estado(self):
        """viajes_en_ventana, el PSI de cada feature y la alerta: True solo
        con la ventana llena y algun PSI sobre el umbral."""
        n = len(self.provincias)
        if n == 0:
            return {"predicciones_en_ventana": 0, "ventana": self.ventana, "umbral": self.umbral,
                    "psi": {}, "alerta": False}
        ref_conteo = self.referencia["n_emergencias"]
        ref_provincia = self.referencia["cod_provincia"]
        valores = {
            "n_emergencias": round(psi(ref_conteo["proporciones"],
                                       proporciones_numericas(self.conteos, ref_conteo["cortes"])), 4),
            "cod_provincia": round(psi(ref_provincia["proporciones"],
                                       proporciones_categoricas(self.provincias, ref_provincia["categorias"])), 4),
        }
        alerta = n >= self.ventana and any(valor > self.umbral for valor in valores.values())
        return {"predicciones_en_ventana": n, "ventana": self.ventana, "umbral": self.umbral,
                "psi": valores, "alerta": bool(alerta)}
