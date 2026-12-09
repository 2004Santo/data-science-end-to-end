"""Genera las dos diapositivas de resultados (Semana 14, Sesion 2) desde los
numeros del monitoreo:

    docs/resultados_tecnico.pdf    para el equipo de datos
    docs/resultados_ejecutivo.pdf  para la coordinacion operativa del ECU 911

Desde psets/proyecto/, despues de python -m monitoreo.desempeno:

    python docs/generar_diapositivas.py
"""

from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd

RAIZ = Path(__file__).resolve().parents[1]
mensual = pd.read_csv(RAIZ / "monitoreo" / "desempeno_mensual.csv")
mensual["etiqueta"] = pd.to_datetime(mensual["mes"]).dt.strftime("%b %y")
anticipados = (mensual["recall"] * mensual["picos"]).round().astype(int)

GRIS, AZUL, ROJO, TEXTO = "#9AA0A6", "#2F6DB5", "#C0392B", "#222222"


def lienzo(titulo, subtitulo):
    figura = plt.figure(figsize=(13.33, 7.5))
    figura.text(0.04, 0.95, titulo, fontsize=19, weight="bold", color=TEXTO, va="top", linespacing=1.3)
    figura.text(0.04, 0.80, subtitulo, fontsize=12, color="#555555", va="top")
    return figura


def bloques(figura, x, y, secciones, tamano=11.5, salto=0.043):
    """Secciones (encabezado, [lineas]) una debajo de otra, sin ajuste automatico."""
    for encabezado, textos in secciones:
        figura.text(x, y, encabezado, fontsize=tamano + 0.5, weight="bold", color=AZUL, va="top")
        y -= salto
        for texto in textos:
            figura.text(x, y, texto, fontsize=tamano, color=TEXTO, va="top")
            y -= salto
        y -= salto * 0.5


# ---------------------------------------------------------------- tecnica
figura = lienzo(
    "El modelo baja el costo 11% frente a no alertar, pero en 5 de 14 meses costó más",
    "Alta demanda en t+3 (> P90 del cantón y día de la semana) · 10 cantones de la OBT ECU 911 · versión 1 de ecu911-alta-demanda",
)
eje = figura.add_axes([0.06, 0.13, 0.48, 0.57])
x = range(len(mensual))
eje.plot(x, mensual["costo_sin_modelo"], color=GRIS, marker="o", label="Sin modelo (línea base)")
eje.plot(x, mensual["costo_por_100"], color=AZUL, marker="o", label="Modelo, umbral 0.1")
peores = mensual["costo_por_100"] > mensual["costo_sin_modelo"]
eje.scatter([i for i in x if peores[i]], mensual.loc[peores, "costo_por_100"], color=ROJO, zorder=3, s=60,
            label="Mes en que el modelo cuesta más")
eje.set_xticks(list(x), mensual["etiqueta"], rotation=45, fontsize=9)
eje.set_ylabel("Costo por 100 cantón-días (FN = 10, FP = 1)")
eje.set_title("Simulación de producción, jul 2025 - ago 2026 (4240 predicciones)", fontsize=11)
eje.legend(fontsize=9, frameon=False)
for lado in ["top", "right"]:
    eje.spines[lado].set_visible(False)
bloques(figura, 0.59, 0.72, [
    ("Modelo y línea base", [
        "Gradient boosting (100 árboles, prof. 3), 9 columnas: conteo de t,",
        "rezagos, medias de 7 y 28 días, día de t+3, provincia, feriado.",
        "Línea base: DummyClassifier (prior), nunca alerta.",
    ]),
    ("Validación y prueba", [
        "Temporal, 5 bloques: AP 0.161 ± 0.057 (al azar: 0.235, optimista).",
        "Prueba desde jul 2025: AP 0.141 vs 0.064; costo 56.70 vs 63.68;",
        "recall 0.281, precisión 0.141 con umbral 0.1.",
    ]),
    ("Monitoreo (simulación de producción)", [
        "5 de 14 meses peor que sin modelo; recall 0 en jul 25 y mar 26.",
        "Latencia p95 4.6 ms, 0 errores; PSI máx. 0.171 (umbral 0.2).",
    ]),
    ("Limitaciones", [
        "Recall < 0.14 en cantones rurales (Nangaritza 0.05, Tulcán 0.08).",
        "La verdad llega ~30 días después del mes; el PSI no ve deriva",
        "conceptual; muestra de 10 de los 224 cantones.",
    ]),
])
figura.savefig(RAIZ / "docs" / "resultados_tecnico.pdf")
plt.close(figura)

# --------------------------------------------------------------- ejecutiva
figura = lienzo(
    "Las alertas avisaron 76 días críticos en 14 meses y compensan sus falsas\nalarmas, pero casi no sirven en los cantones rurales",
    "Alerta de demanda alta de emergencias, 3 días antes, por cantón · 10 cantones · julio 2025 a agosto 2026",
)
eje = figura.add_axes([0.06, 0.13, 0.48, 0.57])
eje.bar(x, anticipados, color=AZUL, label="Días críticos anticipados")
eje.bar(x, mensual["picos"] - anticipados, bottom=anticipados, color=GRIS, label="Días críticos sin aviso")
for i in x:
    eje.text(i, mensual["picos"][i] + 0.8, f"{anticipados[i]}/{mensual['picos'][i]}", ha="center", fontsize=8.5)
eje.set_xticks(list(x), mensual["etiqueta"], rotation=45, fontsize=9)
eje.set_ylabel("Días críticos en los 10 cantones")
eje.legend(fontsize=9, frameon=False, loc="upper left")
for lado in ["top", "right"]:
    eje.spines[lado].set_visible(False)
bloques(figura, 0.59, 0.72, [
    ("Resultado", [
        "De 270 días críticos, 76 tuvieron aviso con 3 días de margen",
        "(unos 5 por mes), a cambio de 33 avisos de más por mes.",
        "Neto: como ahorrar 21 refuerzos de turno por mes, si un día",
        "crítico sin aviso cuesta lo que 10 refuerzos.",
    ]),
    ("Recomendamos", [
        "Usar las alertas como apoyo, no como orden; revisarlas cada mes",
        "y reentrenar si dos meses seguidos no ahorran (marzo-abril 2026).",
    ]),
    ("Necesitamos de ustedes", [
        "Que cada responsable registre si reforzó el turno, y su visto",
        "bueno para reentrenar el modelo cada trimestre.",
    ]),
    ("Lo que no hace", [
        "No anticipa la mayoría de los días críticos (7 de cada 10 llegan",
        "sin aviso); casi no funciona en Nangaritza, Tulcán ni Montalvo;",
        "no reemplaza el criterio del responsable.",
    ]),
])
figura.savefig(RAIZ / "docs" / "resultados_ejecutivo.pdf")
plt.close(figura)
print("docs/resultados_tecnico.pdf y docs/resultados_ejecutivo.pdf")
