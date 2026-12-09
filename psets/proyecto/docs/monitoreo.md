# Monitoreo del modelo en producción

El servicio (`servicio/api.py`) mide su propio funcionamiento y guarda cada predicción en `monitoreo/predicciones.jsonl`: id, momento, versión del modelo, la entrada completa (cantón, fecha t, feriado de t+3, los 29 conteos) y la salida (fecha objetivo t+3, probabilidad, alerta). Con eso, `monitoreo/desempeno.py` une cada predicción con la verdad (si t+3 superó el P90 del cantón) por `cod_canton` y `fecha`.

**Cuándo llega la verdad.** El conteo del día t+3 existe al cerrar ese día, pero el proyecto lo recibe con la publicación mensual de datos abiertos del ECU 911 (la ingesta del PSet 2 es mensual). La verdad de un mes llega, en la práctica, **unos 30 días después de que el mes termina**: entre 30 y 60 días después de cada predicción. `python -m monitoreo.desempeno --hoy AAAA-MM-DD` juzga solo los meses ya publicados a esa fecha. Mientras tanto avisan las métricas tempranas (tasa de alertas, probabilidad media) y la deriva de datos.

## Métricas que se vigilan

| Métrica | Tipo | De dónde sale | Cuándo se conoce | Umbral de alerta |
|---|---|---|---|---|
| Peticiones, errores de validación (422) y de servidor (5xx) | Sistema | `/metricas` (middleware del servicio) | En el momento | Cualquier 5xx; o el lote diario con menos de 10 cantones respondidos (falta un cantón) |
| Latencia p50 y p95 de `/predecir` | Sistema | `/metricas` | En el momento | p95 > 200 ms (hoy 4.6 ms en la simulación): para un lote diario la latencia importa poco; un salto avisa de un problema de la máquina o del modelo cargado |
| `/salud`: modelo cargado y `version_modelo` | Sistema | `/salud` | En el momento | `modelo_cargado` falso, o versión distinta de `@produccion` en MLflow |
| Tasa de alertas del mes | Modelo (indirecta) | `predicciones.jsonl` (`monitoreo.desempeno`, métricas tempranas) | El mismo día | Fuera de 0.03-0.25 durante un mes completo (en prueba fue 0.127 global, entre 0.036 y 0.248 por mes) |
| Probabilidad media del mes | Modelo (indirecta) | `predicciones.jsonl` | El mismo día | Fuera de 0.06-0.10 (prueba: 0.065-0.095) |
| PSI de `n_emergencias` y de `cod_provincia` (ventana de 280 predicciones = 28 días) | Modelo (deriva de datos) | `/deriva` (monitor del servicio) | Cada día, con la ventana llena | PSI > 0.2 en cualquiera de las dos (ver **Deriva**) |
| Costo por 100 cantón-días (FN = 10, FP = 1) contra el costo sin modelo | Modelo (desempeño) | `monitoreo/desempeno.py`: registro + verdad | ~30 días después de cerrar el mes | Mayor que el costo sin modelo dos meses seguidos |
| Recall y AP del mes, y por cantón | Modelo (desempeño) | `monitoreo/desempeno.py` | ~30 días después de cerrar el mes | Recall < 0.14 (la mitad del 0.281 de la prueba) dos meses seguidos |

## Lo que mostró la simulación de producción

`python -m monitoreo.simular_produccion` manda al servicio los 424 días del período de prueba (2025-07-01 a 2026-08-28) por los 10 cantones: 4240 predicciones con la versión 1.

- Sistema: 4240 peticiones, 0 errores de validación, 0 de servidor, latencia p50 4.14 ms y p95 4.57 ms.
- Desempeño total: 540 alertas, 76 de los 270 picos anticipados (recall 0.281), 464 falsas alarmas; costo 56.70 por 100 cantón-días contra 63.68 sin modelo (11% menos).
- Por mes (`monitoreo/desempeno_mensual.csv`) el modelo es muy desigual: ahorra mucho en diciembre de 2025, enero, febrero y mayo de 2026 (entre 17.7 y 29.3 por 100 cantón-días), pero en 5 de 14 meses cuesta más que no tenerlo (julio y septiembre de 2025, marzo, abril y agosto de 2026) y en julio de 2025 y marzo de 2026 no anticipa ningún pico.

**Qué falla del modelo no ve ninguna métrica de sistema:** un modelo que responde rápido, sin errores y con la versión correcta, pero cuyas alertas no caen en los días de pico. En marzo de 2026 el servicio respondió las 310 consultas en ~4 ms, y el recall fue 0: eso solo aparece cuando llega la verdad.

## Deriva

Notebook: [`monitoreo/deriva_proyecto.ipynb`](../monitoreo/deriva_proyecto.ipynb). Usa el modelo que sirve el servicio (versión 1) y el período de prueba. Ventana: 28 días × 10 cantones = **280 predicciones**, lo que recibe el servicio en un mes. Features vigiladas: `n_emergencias` (casillas = deciles de entrenamiento) y `cod_provincia` (la mezcla de cantones que llega).

| Escenario (promedio de ventanas) | PSI `n_emergencias` | PSI `cod_provincia` | Picos | AP | Costo por 100 |
|---|---|---|---|---|---|
| Normal (57 ventanas, empezando cada 7 días) | 0.068 (máx. 0.171) | 0.000 | 18.0 | 0.141 | 56.7 |
| Datos: el ECU 911 registra +10% | 0.035 | 0.000 | 47.5 | 0.311 | 92.5 |
| Datos: registra +30% | 0.313 | 0.000 | 145.5 | 0.744 | 217.9 |
| Datos: registra +60% | 0.320 | 0.000 | 205.0 | 0.850 | 374.1 |
| Datos: Guayaquil deja de llegar | 0.132 | 0.701 | 16.8 | 0.145 | 59.6 |
| Conceptual: 25% de picos impredecibles | 0.068 | 0.000 | 18.0 | 0.132 | 57.0 |
| Conceptual: 50% | 0.068 | 0.000 | 18.0 | 0.121 | 59.1 |
| Conceptual: 100% | 0.068 | 0.000 | 18.0 | 0.117 | 60.5 |

| Umbral de PSI | Falsas alarmas (ventanas normales) | Detecta registro +30% | Detecta Guayaquil sin datos |
|---|---|---|---|
| 0.05 | 64.9% | 100% | 100% |
| 0.10 | 12.3% | 96.5% | 100% |
| 0.15 | 1.8% | 93.0% | 100% |
| **0.20** | **0%** | **86.0%** | **100%** |
| 0.25 | 0% | 68.4% | 100% |

**Umbral elegido: 0.2**, el menor que no da ninguna falsa alarma en las 57 ventanas normales. El máximo de una ventana normal fue 0.171 (la del 13 de enero al 9 de febrero de 2026; las ventanas que empiezan el 6 y el 20 de enero dan 0.140 y 0.138): la temporada de inicio de año ya mueve el PSI hasta ahí sin que nada cambie. Con 0.15 alertaría en 1 de cada 57 ventanas normales, y con 0.10, en 7. Con 0.2 detecta el 86% de las ventanas con un cambio de registro de +30% y todas las ventanas en que falta un cantón. Queda en `servicio/referencia_deriva.json` (cortes, proporciones de entrenamiento, ventana 280, umbral 0.2), que la imagen copia y `/deriva` usa. En la simulación de producción, `/deriva` nunca alertó (máximo 0.171, `monitoreo/deriva_produccion.csv`).

**Qué deriva no detecta la alerta:**

- **La conceptual.** Con picos impredecibles el PSI no se mueve (0.068, igual que una ventana normal) y el costo sube de 56.7 a 60.5, casi el de no tener modelo (63.7). Solo la ve la métrica de desempeño, ~30 días después de cerrar el mes.
- **Un cambio de registro chico (+10%).** El PSI incluso baja (0.035), porque la prueba ya tenía menos emergencias que el entrenamiento y +10% la acerca a la referencia; pero los picos se multiplican por 2.6 contra el P90 viejo y el costo sube de 56.7 a 92.5.
- **Un cambio en un solo cantón.** El PSI de `n_emergencias` mezcla los 10 cantones (Quito ~2000 por día, Nangaritza ~2): si Nangaritza duplica sus conteos, apenas mueve una casilla.

**Si la alerta de deriva se enciende y el desempeño no cambia:** primero se revisa la ingesta (un cantón que no llegó, un mes publicado dos veces, un cambio de formato): esa es la causa más probable de un PSI alto en este proyecto. Si los datos están bien y el costo del mes, cuando llegue, no empeora, se deja el modelo y se actualiza la referencia con el período nuevo; no se reentrena por una deriva que no daña.
