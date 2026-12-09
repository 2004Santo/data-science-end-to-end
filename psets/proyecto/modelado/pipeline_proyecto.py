"""Preparacion de los datos de mi proyecto, lista para produccion.

Proyecto: alta demanda de emergencias del ECU 911 por canton (PSet 2). El
modelo predice, al cerrar el dia t, si el canton tendra alta demanda en t+3
(y_3 = 1 cuando obj_n_emergencias_t3 supera el P90 del canton para ese dia
de la semana, calculado solo con el periodo de entrenamiento).

Las features que decidi en features_proyecto.ipynb viven aqui, dentro de
funciones. Los notebooks de experimentos importan este archivo en vez de
copiar el codigo:

    from pipeline_proyecto import cargar_y_dividir, construir_preparacion

Para comprobar que corre de principio a fin, sin notebook:

    python3 pipeline_proyecto.py
"""

from pathlib import Path

import pandas as pd
from sklearn.compose import ColumnTransformer
from sklearn.impute import SimpleImputer
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder, StandardScaler

# Muestra de la OBT del PSet 2 (10 cantones, no se sube a Git). La ruta sale
# de la ubicacion de este archivo, asi funciona desde cualquier carpeta.
# (Dentro del contenedor del servicio el archivo vive en /app/modelado/, sin
# tres carpetas arriba: ahi no se leen datos, solo se usan las funciones.)
_AQUI = Path(__file__).resolve()
RAIZ_REPO = _AQUI.parents[3] if len(_AQUI.parents) > 3 else _AQUI.parent
RUTA_DATOS = RAIZ_REPO / "data" / "processed" / "obt_emergencias_muestra.csv"

# Conteo futuro del que sale la etiqueta, y la etiqueta que se predice.
CONTEO_FUTURO = "obj_n_emergencias_t3"
OBJETIVO = "y_3"

NUMERICAS = ["n_emergencias", "lag_1d", "lag_4d", "lag_7d", "media_prev_7d", "media_prev_28d"]
CATEGORICAS = ["dia_semana_t3", "cod_provincia"]
YA_LISTAS = ["es_feriado_t3"]

# Division temporal: entrenamiento antes del corte, prueba desde el corte.
CORTE = pd.Timestamp("2025-07-01")
PERCENTIL = 0.9

# Dias de historia que necesita una prediccion: el dia t y los 28 anteriores
# (media_prev_28d mira t-28 ... t-1).
DIAS_HISTORIA = 29

# Costos de la Semana 11: no anticipar un pico (falso negativo) cuesta 10
# veces un refuerzo de turno innecesario (falso positivo). Umbral elegido en
# validacion temporal.
COSTO_FN, COSTO_FP = 10, 1
UMBRAL = 0.1


def leer(ruta=RUTA_DATOS):
    # Los codigos DPA se leen como texto para no perder el cero inicial.
    return pd.read_csv(ruta, dtype={"cod_canton": str, "cod_provincia": str}, parse_dates=["fecha"])


def agregar_rezagos(datos):
    """Los rezagos y medias moviles de n_emergencias, por canton, con la misma
    definicion de la OBT del PSet 2: lag_1d y lag_7d son el conteo de t-1 y
    t-7; media_prev_7d y media_prev_28d, el promedio de los 7 y 28 dias
    anteriores a t (sin incluir t). Se recalculan aqui para que el
    entrenamiento y el servicio usen la misma funcion; sobre la OBT dan los
    mismos valores (diferencia maxima 2e-13). Espera las filas ordenadas por
    canton y fecha, sin dias faltantes."""
    datos = datos.copy()
    por_canton = datos.groupby("cod_canton")["n_emergencias"]
    previo = por_canton.shift(1)
    datos["lag_1d"] = previo
    datos["lag_7d"] = por_canton.shift(7)
    for dias in (7, 28):
        datos[f"media_prev_{dias}d"] = (previo.groupby(datos["cod_canton"]).rolling(dias).mean()
                                        .reset_index(level=0, drop=True))
    return datos


def agregar_features(datos):
    datos = datos.sort_values(["cod_canton", "fecha"]).reset_index(drop=True)
    datos = agregar_rezagos(datos)
    # Feature 1: emergencias del mismo canton 4 dias antes (mismo dia de la
    # semana que t+3).
    datos["lag_4d"] = datos.groupby("cod_canton")["n_emergencias"].shift(4)
    # Feature 2: dia de la semana de t+3 (1 = lunes ... 7 = domingo).
    datos["dia_semana_t3"] = (datos["dia_semana"] + 2) % 7 + 1
    datos["es_feriado_t3"] = datos["es_feriado_t3"].astype(int)
    return datos


def agregar_etiqueta(datos, corte=CORTE):
    """y_3 = 1 si el conteo de t+3 supera el P90 del canton para ese dia de
    la semana. El P90 se calcula solo con las filas de entrenamiento."""
    datos = datos.dropna(subset=[CONTEO_FUTURO]).copy()
    entrenamiento = datos[datos["fecha"] < corte]
    p90 = (entrenamiento.groupby(["cod_canton", "dia_semana_t3"])[CONTEO_FUTURO]
           .quantile(PERCENTIL).rename("p90"))
    datos = datos.join(p90, on=["cod_canton", "dia_semana_t3"])
    datos[OBJETIVO] = (datos[CONTEO_FUTURO] > datos["p90"]).astype(int)
    return datos


def cargar_datos(ruta=RUTA_DATOS, corte=CORTE):
    """Las filas listas para modelar, con features, etiqueta y fecha."""
    return agregar_etiqueta(agregar_features(leer(ruta)), corte)


def cargar_y_dividir(ruta=RUTA_DATOS, corte=CORTE):
    datos = cargar_datos(ruta, corte)
    X = datos[NUMERICAS + CATEGORICAS + YA_LISTAS]
    y = datos[OBJETIVO]
    # El modelo predice el futuro a partir de filas con fecha: se divide por
    # fecha, nunca al azar.
    en_entrenamiento = datos["fecha"] < corte
    return X[en_entrenamiento], X[~en_entrenamiento], y[en_entrenamiento], y[~en_entrenamiento]


def historia_a_filas(cod_canton, cod_provincia, fecha, conteos, es_feriado_t3):
    """Arma, desde lo que sabe quien pide la prediccion al cerrar el dia t, las
    filas que espera agregar_features: una por dia, de t-28 a t, con los
    conteos diarios del canton (el ultimo es el de t). Solo la fila de t
    lleva es_feriado_t3; las anteriores no se usan para predecir."""
    if len(conteos) != DIAS_HISTORIA:
        raise ValueError(f"se esperan {DIAS_HISTORIA} conteos diarios (de t-28 a t), llegaron {len(conteos)}")
    fechas = pd.date_range(end=pd.Timestamp(fecha), periods=DIAS_HISTORIA, freq="D")
    return pd.DataFrame({
        "cod_canton": cod_canton,
        "cod_provincia": cod_provincia,
        "fecha": fechas,
        "dia_semana": fechas.dayofweek + 1,
        "es_feriado_t3": [False] * (DIAS_HISTORIA - 1) + [bool(es_feriado_t3)],
        "n_emergencias": conteos,
    })


def features_de_historia(cod_canton, cod_provincia, fecha, conteos, es_feriado_t3):
    """La fila de features del dia t, lista para el modelo, calculada con
    las mismas funciones que el entrenamiento."""
    filas = agregar_features(historia_a_filas(cod_canton, cod_provincia, fecha, conteos, es_feriado_t3))
    return filas.iloc[[-1]][NUMERICAS + CATEGORICAS + YA_LISTAS]


def costo_por_100(y_real, alertas):
    """Costo de los errores por cada 100 canton-dias, con COSTO_FN y COSTO_FP."""
    y_real = pd.Series(y_real).astype(int).to_numpy()
    alertas = pd.Series(alertas).astype(bool).to_numpy()
    fn = ((y_real == 1) & ~alertas).sum()
    fp = ((y_real == 0) & alertas).sum()
    return round(float((COSTO_FN * fn + COSTO_FP * fp) / len(y_real) * 100), 2)


def construir_preparacion():
    return ColumnTransformer([
        ("numericas", Pipeline([
            ("imputar", SimpleImputer(strategy="median")),
            ("escalar", StandardScaler()),
        ]), NUMERICAS),
        ("categoricas", Pipeline([
            ("imputar", SimpleImputer(strategy="most_frequent")),
            ("codificar", OneHotEncoder(handle_unknown="ignore", sparse_output=False)),
        ]), CATEGORICAS),
        ("ya_listas", "passthrough", YA_LISTAS),
    ])


# Esto corre con "python3 pipeline_proyecto.py", pero no cuando un
# notebook hace "from pipeline_proyecto import ...".
if __name__ == "__main__":
    X_ent, X_prueba, y_ent, y_prueba = cargar_y_dividir()
    preparacion = construir_preparacion()
    X_ent_listo = preparacion.fit_transform(X_ent)
    X_prueba_listo = preparacion.transform(X_prueba)
    print("Entrenamiento:", X_ent_listo.shape, "Prueba:", X_prueba_listo.shape)
    print(f"Tasa de y_3 = 1: entrenamiento {y_ent.mean():.3f}, prueba {y_prueba.mean():.3f}")
    print(list(preparacion.get_feature_names_out()))
