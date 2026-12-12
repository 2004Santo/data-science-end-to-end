# Semana 15, Sesión 2: Laboratorio Integrador II

> Objetivo: aplicar de forma integrada los temas de modelado, despliegue, monitoreo y comunicación del curso.

**Sin lectura nueva.**

## El caso

Dos hoteles en Portugal, uno de ciudad y uno de playa. Cada lunes, el área de ingresos decide qué habitaciones de las llegadas de esa semana vuelve a vender, apostando a que esas reservas se van a cancelar. Las dos formas de equivocarse no cuestan lo mismo:

| Error | Qué pasa | Costo |
|---|---|---|
| Se sobrevende y el huésped llega | Hay que alojarlo en otro hotel | 200 euros |
| No se sobrevende y la reserva se cancela | La habitación queda vacía | 100 euros |

Tu trabajo: un modelo que estime la probabilidad de cancelación de cada reserva, puesto a correr cada lunes, vigilado mes a mes y explicado al stakeholder del negocio.

## Los datos

[`starter/reservas_hotel.parquet`](./starter/reservas_hotel.parquet): 119 208 reservas con llegada entre el 1 de julio de 2015 y el 31 de agosto de 2017, de [Hotel booking demand](https://www.kaggle.com/datasets/jessemostipak/hotel-booking-demand) (Kaggle). Las publicaron Nuno Antonio, Ana de Almeida y Luís Nunes en [*Data in Brief*, 22 (2019), 41-49](https://doi.org/10.1016/j.dib.2018.11.126), con licencia CC BY 4.0. La descripción de cada columna está en la página de Kaggle; el objetivo es `is_canceled`.

El archivo ya está limpio: la fecha de llegada viene armada en `arrival_date`, el texto `"NULL"` de `country`, `agent` y `company` es un nulo, y se quitaron 180 reservas sin huéspedes y 2 con una tarifa imposible. Las filas idénticas se conservan: el dataset no trae identificador (`id_reserva` es el número de fila del original), y los autores dicen que cada fila es una reserva.

## Cómo se trabaja

Todo corre desde la carpeta `starter/`, con MLflow en el puerto 5050:

```
cd laboratorios/semana-15-sesion-02/starter
```

Son seis etapas. En cada una completas los `TODO` del archivo que dice la tabla, corres el script y después `python comprobar.py`. Pasas a la siguiente etapa cuando la tuya dice `OK`: cada script lee lo que dejó el anterior. Los scripts corren sin resolver; la salida de la primera corrida es parte del laboratorio.

| Etapa | Integra | Archivos | `TODO` |
|---|---|---|---|
| 1. El warehouse | Semanas 5 y 11 | `cargar.py` | 1 y 2 |
| 2. Entrenar y elegir | Semanas 9 a 11 | `entrenar.py`, `hotel.py` | 3 a 5 |
| 3. Registrar | Semanas 11 y 13 | `registrar.py` | 6 y 7 |
| 4. Puntuar la semana | Semana 12 | `puntuar_semana.py`, `test_puntuar_semana.py` | 8 a 10 |
| 5. Monitorear y decidir | Semanas 13 a 15 | `monitorear.py` | 11, y dos pasos sin `TODO` |
| 6. Comunicar | Semana 14 | este README | |

`hotel.py` es lo que comparten todas las etapas: las columnas del modelo, la preparación, los costos y `leer(periodo)`, que trae un período desde DuckDB.

## Etapa 1: el warehouse

`cargar.py` crea `hotel.duckdb` con la tabla `reservas` y la vista `reservas_modelo`, que agrega el período de cada reserva: entrenamiento hasta 2016, validación de enero a abril de 2017 y producción de mayo a agosto de 2017. El período de producción hace de "el futuro": el modelo no lo ve hasta la Etapa 5.

```
python cargar.py
```

- [x] Corrí `cargar.py` sin resolver y leí el período provisional.
- [x] TODO 1: el período sale de `arrival_date`.
- [x] TODO 2: el resumen por período muestra reservas, tasa de cancelación y fechas.
- [x] `comprobar.py` dice `Etapa 1: OK`.

**Respuesta 1 (TODO 1 y 2):** con el período provisional, ¿desde qué fecha empezaba la validación? Si el modelo se usa por primera vez en enero de 2017, ¿qué sabría al entrenar que ese día todavía no existe?

Con el período provisional, la validación empezaba el 2015-07-01: era una de cada cinco reservas al azar (`id_reserva % 5 = 0`) de todo el período hasta abril de 2017, y entrenamiento y validación iban los dos del 2015-07-01 al 2017-04-30. Si el modelo se usa por primera vez en enero de 2017, al entrenar así ya habría visto cómo terminaron reservas que llegan entre enero y abril de 2017 (si cancelaron o no), la tasa de cancelación de esos meses y la temporada de 2017: cosas que ese día todavía no pasaron. Con el período por fecha: entrenamiento 78 589 reservas (2015-07-01 a 2016-12-31, tasa de cancelación 0.362), validación 18 442 (2017-01-01 a 2017-04-30, 0.365) y producción 22 177 (2017-05-01 a 2017-08-31, 0.406).

## Etapa 2: entrenar y elegir

`entrenar.py` entrena una regresión logística (la línea base) y un bosque aleatorio, elige el umbral de cada uno por costo en validación y deja las dos corridas en el experimento `cancelaciones-hotel` de MLflow.

```
python entrenar.py
```

- [x] TODO 3: `mejor_umbral` devuelve el umbral de menor costo.
- [x] TODO 4: cada corrida guarda sus métricas y el pipeline como artefacto `modelo`.
- [x] Corrí `entrenar.py` y leí el costo de los dos modelos.
- [x] TODO 5 (`hotel.py`): quité la columna que no se conoce al puntuar, y volví a correr `entrenar.py`.
- [x] `comprobar.py` dice `Etapa 2: OK`.

**Respuesta 2 (antes del TODO 5):** costo 0 y recall 1.0 en los dos modelos. ¿Qué columna lo explica? ¿Qué día se conoce su valor?

`reservation_status`: vale `Canceled`, `No-Show` o `Check-Out`, que es `is_canceled` escrito de otra forma. Por eso la línea base llega a costo 0 con umbral 0.05 y el bosque con umbral 0.25, los dos con recall 1.0 y precision 1.0. Su valor se conoce el día de `reservation_status_date`: cuando la reserva se cancela o cuando el huésped hace el check-out, nunca el lunes en que se decide qué sobrevender.

**Respuesta 3 (después del TODO 5):** ¿qué modelo gana, con qué umbral y qué costo? ¿Cuánto ahorra, en euros y en porcentaje, frente a no sobrevender nunca?

Gana el bosque aleatorio: umbral 0.45, costo 422 400 euros en validación (recall 0.6155, precision 0.8354), contra 444 600 de la regresión logística (umbral 0.55, recall 0.4961). No sobrevender nunca cuesta 673 600 euros: el bosque ahorra 251 200 euros, un 37.3%.

## Etapa 3: registrar

`registrar.py` toma la corrida más barata de la última ejecución de `entrenar.py`, la registra como una versión nueva de `cancelaciones-hotel` con su umbral como etiqueta y le pone el alias `produccion`.

```
python registrar.py
```

- [x] TODO 6: las corridas quedan ordenadas por `metrics.costo_validacion`.
- [x] TODO 7: la versión nueva tiene el alias `produccion`.
- [x] Vi la versión, su etiqueta `umbral` y su corrida en la pestaña **Models** de MLflow.
- [x] `comprobar.py` dice `Etapa 3: OK`.

**Respuesta 4:** en MLflow, el experimento tiene también las corridas con costo 0. ¿Por qué `registrar.py` no eligió una de ellas? Si alguien pregunta dentro de un mes con qué columnas se entrenó el modelo de `produccion`, ¿dónde lo ves?

Porque `registrar.py` solo mira las corridas de la última ejecución de `entrenar.py` (el `params.ejecucion` más reciente), y las de costo 0 son de una ejecución anterior, la que todavía usaba `reservation_status`. Si ordenara todas las corridas del experimento por costo, habría registrado una de esas. Las columnas están en la corrida de donde salió la versión: en **Models** → `cancelaciones-hotel` → versión 1 → enlace a la corrida (`bosque`) → **Parameters** → `columnas`, que `entrenar.py` guarda en cada corrida. También el `umbral` (0.45) queda como etiqueta de la versión.

## Etapa 4: puntuar la semana

`puntuar_semana.py` carga la versión `produccion` y su umbral desde el registro, trae de DuckDB las llegadas de la semana y escribe `semana_<lunes>.csv`, con la versión que puntuó cada reserva.

```
python puntuar_semana.py 2017-08-07
pytest -v
```

- [x] TODO 8: la consulta trae las llegadas del lunes al domingo.
- [x] TODO 9: `puntuar` devuelve las cinco columnas del docstring.
- [x] TODO 10: `test_sobrevender_sigue_al_umbral` tiene sus `assert`, y `pytest -v` pasa.
- [x] `comprobar.py` dice `Etapa 4: OK`.

**Respuesta 5:** ¿cuántas llegadas tiene la semana del 7 de agosto y cuántas se sobrevenden? Esta decisión se toma en lote, el lunes. ¿Qué tendría que pasar en el hotel para que hiciera falta puntuar cada reserva en línea, al momento de hacerla?

La semana del 7 al 13 de agosto tiene 1089 llegadas, y con la versión 1 (umbral 0.45) se sobrevenden 260, el 23.9%. Haría falta puntuar en línea si la decisión tuviera que tomarse en el momento de la reserva y no el lunes: por ejemplo, si el hotel quisiera pedir depósito o cambiar el precio según el riesgo de cancelación de quien está reservando, o si en temporada alta llegaran muchas reservas de último minuto (lead_time de 0 a 2 días) que se hacen y llegan antes del lunes siguiente, cuando el lote ya corrió.

**Respuesta 6 (TODO 10):** antes de escribir los `assert`, ¿qué decía `pytest` de `test_sobrevender_sigue_al_umbral`? ¿Por qué eso no prueba nada?

Decía `PASSED` (`3 passed`). Una prueba sin `assert` solo falla si el código lanza una excepción: `puntuar` podía marcar `sobrevender` siempre en `False`, o siempre en `True`, y la prueba pasaba igual. No compara la salida con nada, así que no puede detectar el error que dice probar.

## Etapa 5: monitorear y decidir

`monitorear.py` puntúa las reservas de mayo a agosto de 2017 con la versión `produccion` y arma, mes por mes, el recall, el costo con y sin modelo, el PSI de `lead_time` contra el entrenamiento y una decisión. Después, la tasa de reubicación de los huéspedes de Portugal y del resto. El criterio está en las constantes del principio del archivo.

```
python monitorear.py
```

- [x] TODO 11: `psi`, la misma función de la Semana 14, Sesión 1.
- [x] `con_decision`, sin `TODO`: sigue el docstring.
- [x] `reubicados_por_grupo`, sin `TODO`: sigue el docstring.
- [x] `comprobar.py` dice `Etapa 5: OK`.

**Respuesta 7:** ¿qué meses dicen `ajustar`, y por cuál de las dos condiciones cada uno? ¿Algún mes dice `retirar`? ¿Qué significa eso en euros?

Julio y agosto dicen `ajustar`. Julio por las dos condiciones: recall 0.509, debajo de 0.523 (0.85 × 0.6155 de validación), y PSI de `lead_time` 0.308, sobre 0.25. Agosto solo por el recall, 0.471 (su PSI, 0.227, no pasa el umbral). Mayo (recall 0.630, PSI 0.162) y junio (0.633, 0.234) dicen `mantener`. Ningún mes dice `retirar`: cada mes el modelo cuesta menos que no sobrevender. En euros: mayo 150 500 contra 276 200 (ahorra 125 700, 45.5%), junio 144 600 contra 243 800 (99 200, 40.7%), julio 165 400 contra 198 400 (33 000, 16.6%) y agosto 148 500 contra 181 400 (32 900, 18.1%). En total, 609 000 contra 899 800: 290 800 euros (32.3%), pero el ahorro mensual bajó a menos de la mitad en el verano.

**Respuesta 8:** el PSI compara cada mes contra todo el entrenamiento, que incluye eneros y febreros. ¿El PSI de julio mide deriva, o mide el verano? ¿Contra qué referencia compararías julio de 2017?

Mide sobre todo el verano. En verano se reserva con mucha más anticipación: el `lead_time` medio de entrenamiento es 101 días, el de los julios de entrenamiento 124 y el de julio de 2017, 153. Comparar julio contra todo el año mezcla estacionalidad con deriva. Lo compararía contra el mismo mes del entrenamiento (julio de 2015 y 2016): con esa referencia, el PSI de julio de 2017 baja de 0.308 a 0.096, y el de agosto de 0.227 a 0.128. Lo que queda es la deriva real (las reservas de 2017 se hacen todavía antes que las de los veranos anteriores), y ninguno pasa 0.25: con esa referencia, julio diría `ajustar` solo por el recall.

**Respuesta 9:** ¿qué meses salen para revisar? De cada 100 huéspedes de Portugal que llegaron en julio, ¿a cuántos se reubicó? ¿Y del resto? `country` es una columna del modelo: ¿la dejarías? ¿Qué necesitas saber para decidirlo, y quién decide?

Salen para revisar julio y agosto. En julio, de cada 100 huéspedes de Portugal que llegaron, el modelo reubicó a 16 (tasa 0.164); del resto, a 9 (0.089): 1.8 veces más. En agosto, 15 contra 7 (0.146 contra 0.066, 2.2 veces). En mayo y junio no pasaba (0.062 contra 0.069 y 0.061 contra 0.092). El modelo usa `country` porque en entrenamiento las reservas de Portugal cancelan mucho más (56% contra 20% del resto). Sin `country`, el bosque cuesta 437 400 en validación (15 000 más) y 647 200 en producción (38 200 más), pero la tasa de reubicación de Portugal baja a 2.4% en julio. No la dejaría sin antes saber: si la diferencia viene del país o de algo que el país representa (grupos, agencias, tipo de depósito, que se podrían usar en su lugar), si la ley y la política del hotel permiten tratar distinto a un huésped por su nacionalidad, y cuánto cuesta quitarla (los 38 200 euros). Lo decide la gerencia del hotel con su área legal o de cumplimiento; el equipo de datos le lleva estos números.

## Etapa 6: comunicar

Con los números de `monitoreo.csv` y `reubicados.csv`, escribe lo que le dirías el 1 de septiembre de 2017 a la gerencia del hotel, que decide si el modelo sigue.

**El título (la conclusión, en una oración):**

El modelo ahorró 290 800 euros entre mayo y agosto frente a no sobrevender, pero en el verano su ahorro cayó de 46% a 17% por mes: hay que reentrenarlo, no apagarlo.

**El número que la sostiene, en euros, con su supuesto:**

Con el modelo, los errores costaron 609 000 euros; sin sobrevender, habrían costado 899 800: 290 800 euros menos (32%). En mayo y junio ahorró 41-46% por mes; en julio y agosto, 17-18%. Supuesto: reubicar a un huésped cuesta 200 euros y una habitación vacía 100, y la alternativa al modelo es no sobrevender ninguna habitación.

**La limitación que tienen que conocer:**

El modelo detecta cada vez menos cancelaciones: en mayo marcaba 63 de cada 100 reservas que se cancelaron y en agosto 47. Además, reubica más a los huéspedes de Portugal: en julio, a 16 de cada 100 que llegaron, contra 9 de cada 100 del resto, porque usa el país del huésped.

**El pedido (qué decisión necesitas de ellos):**

Que aprueben reentrenar el modelo con las reservas hasta agosto de 2017 antes de la próxima temporada, y que decidan con el área legal si el modelo puede seguir usando el país del huésped: quitarlo cuesta unos 38 000 euros en cuatro meses y deja de reubicar de más a los huéspedes de Portugal.

## Etapas completadas

| Etapa | Estado | Qué quedó | Dónde verlo |
|---|---|---|---|
| 1. El warehouse | ✅ | `hotel.duckdb` con entrenamiento, validación y producción separados por fecha | `starter/cargar.py`, Respuesta 1 |
| 2. Entrenar y elegir | ✅ | Bosque aleatorio, umbral 0.45, 422 400 euros en validación | `starter/entrenar.py`, `starter/hotel.py`, Respuestas 2 y 3 |
| 3. Registrar | ✅ | Versión 1 de `cancelaciones-hotel` con el alias `produccion` | `starter/registrar.py`, Respuesta 4 |
| 4. Puntuar la semana | ✅ | 1089 llegadas del 7 de agosto, 260 se sobrevenden; 3 pruebas pasan | `starter/puntuar_semana.py`, `starter/test_puntuar_semana.py`, Respuestas 5 y 6 |
| 5. Monitorear y decidir | ✅ | Mayo y junio `mantener`, julio y agosto `ajustar` | `starter/monitorear.py`, Respuestas 7 a 9 |
| 6. Comunicar | ✅ | Título, número, limitación y pedido para la gerencia | [Etapa 6](#etapa-6-comunicar), en este README |

## Checklist final

- [x] `python comprobar.py` dice `OK` en las cinco etapas.
- [x] `pytest -v` pasa.
- [x] Las nueve respuestas y la Etapa 6 están escritas, con sus números.
- [x] Hiciste commit y push de `starter/` y de este README a tu fork (`hotel.duckdb` y el registro de MLflow no se suben).

**Si terminas antes:** agrega `assigned_room_type` a `CATEGORICAS`, vuelve a correr `entrenar.py` y compara el costo. ¿Cuándo se conoce el tipo de habitación asignada? ¿La usarías para puntuar la semana?

Con `assigned_room_type`, el bosque cuesta 419 900 euros en validación (umbral 0.55), 2 500 menos que sin ella (lo entrené con el mismo bosque, la misma preparación y `mejor_umbral` de `entrenar.py`, pero sin registrar la corrida, para no mover la versión `produccion` que usan las Etapas 4 y 5). Pero el tipo de habitación asignada se conoce recién cuando el huésped llega y se le da la habitación: en el 14.5% de las reservas de entrenamiento es distinta de la reservada, y en esas la tasa de cancelación es 4.7%, contra 41.6% cuando es la misma, porque a una reserva que se canceló casi nunca se le cambia la habitación. Es otra fuga, más chica que `reservation_status`: no la usaría para puntuar el lunes, porque ese día las llegadas de la semana todavía no tienen habitación asignada.
