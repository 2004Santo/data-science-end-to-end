"""Pruebas de pipeline_proyecto.py. Desde la raiz del fork:

    pytest psets/proyecto -v

No leen data/: cada prueba arma sus propios cantones y dias escritos a mano,
asi corren igual en GitHub Actions, donde la OBT no existe.
"""

import numpy as np
import pandas as pd
import pytest

from modelado.pipeline_proyecto import (
    CATEGORICAS,
    CONTEO_FUTURO,
    DIAS_HISTORIA,
    NUMERICAS,
    OBJETIVO,
    YA_LISTAS,
    agregar_etiqueta,
    agregar_features,
    construir_preparacion,
    costo_por_100,
    features_de_historia,
)


def dias_de_prueba(conteos, cod_canton="1701", cod_provincia="17", desde="2025-01-06"):
    """Un canton con un conteo por dia, desde un lunes."""
    fechas = pd.date_range(desde, periods=len(conteos), freq="D")
    return pd.DataFrame({
        "cod_canton": cod_canton,
        "cod_provincia": cod_provincia,
        "fecha": fechas,
        "dia_semana": fechas.dayofweek + 1,
        "es_feriado_t3": False,
        "n_emergencias": conteos,
    })


def test_el_objetivo_no_entra_al_modelo():
    columnas_modelo = NUMERICAS + CATEGORICAS + YA_LISTAS
    assert OBJETIVO not in columnas_modelo
    assert CONTEO_FUTURO not in columnas_modelo


def test_rezagos_calculados_a_mano():
    # Conteos 1, 2, ..., 30: en el dia 30 (valor 30) los calculos son faciles.
    datos = agregar_features(dias_de_prueba(list(range(1, 31))))
    ultimo = datos.iloc[-1]
    assert ultimo["lag_1d"] == 29
    assert ultimo["lag_4d"] == 26
    assert ultimo["lag_7d"] == 23
    assert ultimo["media_prev_7d"] == pytest.approx(np.mean(range(23, 30)))   # 23 ... 29
    assert ultimo["media_prev_28d"] == pytest.approx(np.mean(range(2, 30)))   # 2 ... 29


def test_dia_semana_t3():
    # El 2025-01-06 es lunes (1): t+3 es jueves (4). El domingo (7) cae en miercoles (3).
    datos = agregar_features(dias_de_prueba([5] * 7))
    assert list(datos["dia_semana"]) == [1, 2, 3, 4, 5, 6, 7]
    assert list(datos["dia_semana_t3"]) == [4, 5, 6, 7, 1, 2, 3]


def test_las_features_no_miran_el_futuro():
    conteos = list(range(1, 41))
    antes = agregar_features(dias_de_prueba(conteos))
    # Cambiar el conteo del ultimo dia no puede mover las features de los dias anteriores.
    conteos[-1] = 10_000
    despues = agregar_features(dias_de_prueba(conteos))
    columnas = ["lag_1d", "lag_4d", "lag_7d", "media_prev_7d", "media_prev_28d"]
    pd.testing.assert_frame_equal(antes[columnas].iloc[:-1], despues[columnas].iloc[:-1])
    # Y la del propio dia tampoco: las medias son de los dias anteriores.
    assert antes["media_prev_7d"].iloc[-1] == despues["media_prev_7d"].iloc[-1]


def test_cantones_no_se_mezclan():
    uno = dias_de_prueba([100] * 10, cod_canton="0101", cod_provincia="01")
    otro = dias_de_prueba([1] * 10, cod_canton="1903", cod_provincia="19")
    datos = agregar_features(pd.concat([otro, uno]))
    del_otro = datos[datos["cod_canton"] == "1903"]
    # El primer dia del canton chico no hereda el conteo del canton grande.
    assert pd.isna(del_otro["lag_1d"].iloc[0])
    assert (del_otro["lag_1d"].dropna() == 1).all()


def test_p90_solo_con_entrenamiento():
    # 8 semanas: las 4 primeras en entrenamiento (conteo 10), las 4 ultimas en
    # prueba (conteo 1000). Si el P90 usara la prueba, el umbral subiria y
    # los dias de prueba dejarian de ser alta demanda.
    datos = dias_de_prueba([10] * 28 + [1000] * 28)
    datos = agregar_features(datos)
    datos[CONTEO_FUTURO] = datos["n_emergencias"]
    corte = datos["fecha"].iloc[28]
    etiquetados = agregar_etiqueta(datos, corte)
    assert (etiquetados.loc[etiquetados["fecha"] < corte, "p90"] == 10).all()
    assert etiquetados.loc[etiquetados["fecha"] >= corte, OBJETIVO].eq(1).all()


def test_preparacion_acepta_una_provincia_nueva():
    entrenamiento = agregar_features(dias_de_prueba(list(range(1, 41))))
    nueva = agregar_features(dias_de_prueba(list(range(1, 41)), cod_canton="2401", cod_provincia="24"))
    columnas = NUMERICAS + CATEGORICAS + YA_LISTAS
    preparacion = construir_preparacion().fit(entrenamiento[columnas])
    transformada = preparacion.transform(nueva[columnas])
    assert transformada.shape[0] == len(nueva)
    assert not np.isnan(transformada).any()


def test_features_de_historia_igual_que_entrenamiento():
    conteos = [float(c) for c in range(50, 50 + DIAS_HISTORIA)]
    fila = features_de_historia("1701", "17", "2025-02-03", conteos, True)
    tabla = agregar_features(dias_de_prueba(conteos, desde="2025-01-06"))
    esperado = tabla.iloc[[-1]][NUMERICAS + CATEGORICAS + YA_LISTAS].reset_index(drop=True)
    esperado["es_feriado_t3"] = 1
    pd.testing.assert_frame_equal(fila.reset_index(drop=True), esperado, check_dtype=False)


def test_historia_incompleta_se_rechaza():
    with pytest.raises(ValueError):
        features_de_historia("1701", "17", "2025-02-03", [1, 2, 3], False)


def test_costo_por_100():
    # 10 canton-dias: 2 picos no anticipados (10 c/u) y 3 alertas de mas (1 c/u) = 23 por 10 dias.
    y = [1, 1, 1, 0, 0, 0, 0, 0, 0, 0]
    alertas = [1, 0, 0, 1, 1, 1, 0, 0, 0, 0]
    assert costo_por_100(y, alertas) == 230.0
