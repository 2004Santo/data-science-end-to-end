# Criterio de ajuste y retirada del modelo

Modelo: `ecu911-alta-demanda@produccion` (versión 1, gradient boosting). Alerta al responsable operativo de cada cantón cuando la probabilidad de alta demanda en t+3 es ≥ 0.1. Las métricas salen del monitoreo que ya existe: `/metricas` y `/deriva` del servicio, y `monitoreo/desempeno.py` (costo por 100 cantón-días con FN = 10 y FP = 1, recall y AP, por mes y por cantón). El criterio se escribió con los números de la prueba temporal como referencia: costo 56.70 por 100 cantón-días con el modelo y 63.68 sin él, recall 0.281.

## Qué reemplaza al modelo si se apaga

La línea base de la Semana 11: **ninguna alerta del modelo**. Los responsables vuelven al proceso de antes: arman los turnos con su experiencia y el calendario (feriados, fines de semana, eventos conocidos), sin una señal de que t+3 viene alto. En la prueba eso costó 63.68 por 100 cantón-días: se pierden, en promedio, 76 de los 270 picos que el modelo anticipaba en 14 meses (unos 5 por mes en los 10 cantones), y se ahorran las 464 falsas alarmas (unas 33 por mes) que hoy hay que revisar. El servicio puede seguir corriendo y registrando predicciones (sin mandar alertas) para comparar una versión nueva contra la realidad antes de volver a encenderlo.

## Las condiciones

| # | Respuesta | Métrica (de dónde sale) | Umbral | Períodos seguidos | Por qué ese número | Riesgo que cubre |
|---|---|---|---|---|---|---|
| 1 | **Revisar** (la ingesta y el servicio, no el modelo) | Errores de servidor (`/metricas`) o lote diario con menos de 10 cantones respondidos | Cualquiera | 1 día | Un día sin alerta para un cantón es un día en que su responsable trabaja a ciegas; no hay que esperar. | Operativo |
| 2 | **Revisar** (los datos) | PSI de `n_emergencias` o de `cod_provincia` (`/deriva`, ventana de 280) | > 0.2 | 1 ventana | 0.2 no se pasó en ninguna de las 57 ventanas normales (máximo 0.171); cuando se pasa, lo más probable es un problema de ingesta (un cantón que no llegó, un cambio de registro), que se arregla en los datos. | Operativo |
| 3 | **Ajustar** (reentrenar con los meses nuevos, recalcular P90 y umbral) | Costo por 100 cantón-días del mes vs. sin modelo (`desempeno.py`) | Costo con modelo > costo sin modelo | 2 meses | Un mes solo es ruidoso: con ~18 picos por mes, un mes malo puede ser suerte (pasó en julio y septiembre de 2025, separados). Dos seguidos ya no. | Operativo |
| 4 | **Ajustar** | Recall del mes (`desempeno.py`) | < 0.14 (la mitad del 0.281 de la prueba) | 2 meses | Mismo motivo que la 3; el recall mira solo los picos perdidos, que son el error caro (10 veces una falsa alarma). | Operativo |
| 5 | **Retirar** (apagar las alertas, volver a la línea base) | Costo promedio de los últimos 3 meses con modelo vs. sin modelo (`desempeno.py`) | Con modelo ≥ sin modelo | 3 meses (promedio móvil) | Si en un trimestre completo el modelo no ahorra nada, las alertas solo agregan trabajo (falsas alarmas) sin anticipar picos. Tres meses cubren una temporada y absorben meses aislados malos. | Operativo y ético: un responsable que recibe alertas inútiles deja de leerlas, también las buenas |
| 6 | **Revisar con el responsable del cantón**; si se repite el semestre siguiente, **ajustar** (modelo o umbral por cantón) | Recall por cantón en los últimos 6 meses (`desempeno.py`, desagregado por `cod_canton`) | < 0.14 (la mitad del recall total), con al menos **10 picos** en el semestre | 1 semestre | Con menos de 10 picos, un recall de 0 o de 1 es azar (Portoviejo tuvo 2 picos en 14 meses). 10 picos en 6 meses es lo mínimo para que 0.14 signifique "pierde casi todos". | **Ético** (ver abajo) |

El grupo de la condición 6: **los cantones pequeños y rurales** (en la muestra, Nangaritza, Paltas, Montalvo y Tulcán, con 2 a 80 emergencias diarias). Ahí un error del modelo cae sobre alguien distinto: su población tiene menos recursos (menos ambulancias, más distancia al hospital), así que un pico no anticipado cuesta más que en Quito o Guayaquil, donde hay capacidad de sobra para absorberlo, y sus habitantes no tienen cómo reclamar por una alerta que nunca llegó. Además, el modelo los ve peor: su P90 se calcula sobre conteos muy chicos, donde un día con 3 emergencias en vez de 2 ya es "alta demanda". En la prueba, Nangaritza tuvo 58 picos y el modelo anticipó 3 (recall 0.052); Tulcán, 24 y 2 (0.083); Montalvo, 22 y 3 (0.136); contra Cuenca, 37 y 22 (0.595).

## Quién decide y quién se entera

| Respuesta | Quién decide | Quién se entera |
|---|---|---|
| Revisar (1, 2) | El equipo de datos, el mismo día | El responsable de la ingesta del PSet 2; si un cantón queda sin alerta, su responsable operativo ("hoy no hay alerta para su cantón") |
| Revisar por cantón (6) | El equipo de datos con el responsable operativo de ese cantón | La coordinación zonal del ECU 911 |
| Ajustar (3, 4) | El equipo de datos propone la versión nueva; la aprueba la coordinación operativa que usa las alertas | Todos los responsables cantonales: puede cambiar cuántas alertas reciben |
| Retirar (5) | La coordinación operativa del ECU 911, con el informe del equipo de datos | Todos los responsables cantonales (las alertas se apagan desde una fecha, y vuelven a planificar como antes) y quien financia el proyecto |

**Para volver a producción**, una versión nueva tiene que: (1) entrenarse con los datos hasta el último mes publicado y evaluarse en una prueba temporal posterior al entrenamiento; (2) tener menor costo por 100 cantón-días que no tener modelo en esa prueba y en al menos 2 de los últimos 3 meses; (3) no tener ningún cantón con al menos 10 picos y recall < 0.14; (4) pasar `pytest psets/proyecto`; (5) quedar registrada en MLflow con la etiqueta `validacion` que explique la decisión (`docs/despliegue.md`, **Versionado y registro**).

## Con los datos del monitoreo de las Semanas 13 y 14

Con la simulación de producción (`monitoreo/desempeno_mensual.csv`, julio de 2025 a agosto de 2026):

- **Condición 3 y 4 (ajustar): se cumplieron en abril de 2026.** Marzo costó 51.94 contra 48.39 sin modelo, y abril 78.00 contra 76.67; el recall fue 0.000 y 0.087. Con la verdad publicada ~30 días después de cada mes, el aviso habría llegado a fines de mayo de 2026.
- **Condición 5 (retirar): justo en el límite en agosto de 2026.** El promedio de junio a agosto es 50.18 con el modelo y 50.18 sin él: el modelo dejó de ahorrar en el trimestre. Por el criterio (≥), se apaga, salvo que la versión ajustada por la condición 3 ya esté en producción.
- **Condición 6 (por cantón): Nangaritza, Tulcán, Montalvo y Quito** quedan debajo de 0.14 con al menos 10 picos en los 14 meses (Quito: 11 picos, ninguno anticipado). Paltas queda en 0.182.
- Condiciones 1 y 2: nunca (0 errores de servidor; PSI máximo 0.171).

## Lo que este criterio no ve

- **Una caída en un cantón con pocos picos.** Portoviejo tuvo 2 picos en 14 meses: si el modelo dejara de anticipar todos sus picos, la condición 6 no lo juzga (menos de 10), y en el total de 10 cantones no se nota.
- **Los dos meses de demora de la verdad.** Una deriva conceptual que empieza el 1 de un mes (un cambio en el protocolo de despacho, una emergencia sanitaria) no mueve el PSI ni la tasa de alertas, y no aparece en el costo hasta ~30 días después de que el mes termina: entre 1 y 2 meses de alertas malas sin ninguna condición cumplida.
- **Alertas correctas que nadie usa.** Si los responsables dejan de leer las alertas, el modelo sigue "acertando" en el monitoreo y ninguna condición se cumple, pero no evita ningún pico. Habría que medir si la alerta cambió el turno (fuera de este monitoreo).
