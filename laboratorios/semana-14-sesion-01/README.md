# Semana 14, Sesión 1: Monitoreo en producción II: deriva de datos y deriva conceptual

> Objetivo de la sesión: distinguir deriva de datos de deriva conceptual en el modelo de tu proyecto, y diseñar una alerta que detecte cuál de las dos lo está degradando.

**Lectura previa de esta sesión:** ["Data Drift vs. Concept Drift and Why Monitoring for Them is Important"](https://medium.com/whylabs/data-drift-vs-concept-drift-and-why-monitoring-for-them-is-important-a68c08b141f0), WhyLabs.

**Referencia de esta sesión:** *Designing Machine Learning Systems*, Cap. 9: Continual Learning and Test in Production.

## Requisitos antes de esta sesión

Nada nuevo que instalar. El Ejercicio 1 es un notebook (simula la deriva y elige el umbral); el Ejercicio 2, un script del servicio (la alerta queda ahí, corriendo con cada predicción).

## Antes de empezar

A partir de la lectura previa:

**Según el artículo, ¿qué es la deriva de datos y qué es la deriva conceptual? Da un ejemplo de cada una.**

Deriva de datos: cambia la distribución de las entradas, P(X), y la relación entre entradas y salida queda igual. Ejemplo: una app empieza a recibir usuarios de otro país o de otra edad, o un sensor se recalibra y mide en otra escala. Deriva conceptual: cambia la relación entre las entradas y lo que se predice, P(Y|X), aunque las entradas se vean iguales. Ejemplo: los defraudadores cambian su forma de operar, o en la pandemia los mismos clientes cambiaron qué compraban; lo que antes predecía la compra deja de hacerlo.

**¿Por qué el artículo dice que hay que monitorear las dos, y no solo el desempeño del modelo?**

Porque el desempeño necesita la verdad, que muchas veces llega tarde (o no llega), y cuando se ve la caída el daño ya está hecho. La deriva de datos se ve en el momento, con solo mirar las entradas, y avisa antes; pero no toda deriva de datos daña al modelo, y la deriva conceptual no se ve en las entradas. Mirando las dos (y el desempeño cuando llega) se sabe qué cambió y qué hacer: revisar los datos, reentrenar con datos nuevos o cambiar el modelo.

## Pregunta de apertura

Desde el 16 de noviembre, el modelo de la tarifa se equivoca casi cuatro veces más que en prueba. Los viajes que recibe son del mismo tipo que los de octubre: las mismas zonas, las mismas distancias, las mismas horas. ¿Qué cambió, entonces? ¿Lo hubieras detectado mirando solo los viajes que llegan?

Cambió lo que se cobra por el mismo viaje: la relación entre el viaje y la tarifa (por ejemplo, un aumento de la tarifa por taxímetro), que es deriva conceptual. El error subió solo en los viajes de taxímetro (MAE 4.75 y 4.62 en las semanas del 16 y 23) y no en los de tarifa fija (0.33 y 0.22). Mirando solo los viajes que llegan no lo habría detectado: zonas, distancias y horas son las de octubre; solo se ve al comparar lo estimado con lo cobrado.

## Ejercicio 1: ¿deriva de datos o deriva conceptual?

Carpeta: [`starter/ejercicio1/`](./starter/ejercicio1/). [`ejercicio1_deriva.ipynb`](./starter/ejercicio1/ejercicio1_deriva.ipynb) entrena la versión 1 del modelo de la tarifa y simula semanas de 300 viajes: semanas normales, semanas de feriado con más viajes al aeropuerto (deriva de datos) y semanas con un aumento de la tarifa por taxímetro (deriva conceptual). Para cada una mide el PSI de dos features contra los viajes de entrenamiento y el MAE del modelo. Los 4 `TODO`: la fórmula del PSI, medir 200 semanas normales, y las dos derivas simuladas.

Corre todas las celdas antes de tocar nada (**Run All**).

**Respuesta 1 (TODO 1 y 2):** antes de medir las semanas normales, ¿qué PSI esperas para una semana en la que nada cambió? Después de medirlas: ¿cuál fue el máximo en 200 semanas?

Antes de medir: un PSI bajo pero no cero (unos 0.02-0.05), porque 300 viajes al azar nunca reparten exactamente igual que los de entrenamiento. Medido en 200 semanas normales: promedio 0.0497 en distancia y 0.0354 en zona; percentil 95 0.0923 y 0.0795; máximo 0.1214 y 0.1091. La prueba completa contra entrenamiento da 0.0174 y 0.0089 (con más viajes, menos ruido).

**Respuesta 2 (TODO 3 y 4):** antes de correr, ¿qué esperas que pase con el PSI y con el MAE en la semana de feriado? ¿Y en la semana del aumento?

Antes de correr: en la semana de feriado, el PSI de las dos features sube (más viajes desde el aeropuerto y más largos) y el MAE casi no cambia, porque el modelo ya conoce esos viajes. En la del aumento, el PSI no cambia (los viajes son los mismos) y el MAE sube mucho. Así fue: feriado con peso 4, PSI 0.1887 y 0.1964 con MAE 0.9694; aumento de 20%, PSI 0.0767 y 0.0615 con MAE 4.1638.

**Respuesta 3 (Paso 4):** en la semana de feriado con peso 8, el PSI es más de diez veces el de una semana normal. ¿Empeoró el modelo? ¿Por qué?

No, mejoró: con peso 8 el PSI es 0.5422 en distancia y 0.4193 en zona (más de diez veces el 0.05 de una semana normal), pero el MAE bajó de 1.19 (peso 1) a 0.94. Los viajes del aeropuerto tienen tarifa fija de 70 dólares, que el modelo aprendió casi sin error; una semana con más de esos viajes tiene más casos fáciles. El PSI dice que lo que llega es distinto, no que el modelo se equivoque más.

**Respuesta 4 (Paso 5):** ¿qué umbral de PSI elegirías para la alerta, y con qué dos números de la tabla lo justificas?

0.15. En las 200 semanas normales, con 0.15 no hay ninguna falsa alarma (el máximo fue 0.1214), y detecta el 97.5% de las semanas de feriado con peso 4. Con 0.10 detectaría el 100%, pero alertaría en el 4% de las semanas normales (unas 2 al año sin que nada cambie); con 0.20, la detección cae a 71.5%.

**Lo que mostró la simulación:**

| Escenario | PSI de distancia | PSI de zona | MAE |
|---|---|---|---|
| Semanas normales (máximo de 200) | 0.1214 | 0.1091 | 1.3164 |
| Feriado, aeropuerto ×4 (promedio de 10) | 0.2211 | 0.1965 | 1.0441 |
| Aumento de 20% (promedio de 10) | 0.0456 | 0.0426 | 4.0505 |

En las semanas normales el MAE promedio fue 1.1639 (percentil 95: 1.2672). Umbral elegido: 0.15 (0% de falsas alarmas, 97.5% de detección del feriado ×4).

## Durante el ConcepTest

**Tu voto, antes de discutir en pareja** (A, B, C o D):

Sin letra: las opciones se proyectaron en clase y no están en este README. En palabras: la deriva de los datos y la del concepto son distintas. Que las entradas cambien no prueba que el modelo empeoró, y que no cambien no prueba que siga bien.

**Tu razonamiento:**

En la semana de feriado con peso 8 el PSI subió a 0.54 y el MAE bajó a 0.94. Con el aumento de 20% de la tarifa, el PSI se quedó normal (0.08) y el MAE subió a 4.16. Una alerta de PSI avisa que hay que mirar, no que hay que reentrenar, y el peor caso no lo detecta.

**Después de discutir en pareja, ¿cambiaste de voto? ¿Por qué?**

No tengo anotada una discusión en pareja. Cambiaría de posición si los datos nuevos salieran del rango que el modelo vio al entrenar: ahí un PSI alto sí anticipa errores.

## Ejercicio 2: la alerta, en el servicio

Solo o en pareja. Carpeta: [`starter/ejercicio2/`](./starter/ejercicio2/). El servicio de la tarifa de la sesión pasada tiene ahora una ruta `/deriva`. [`deriva.py`](./starter/ejercicio2/deriva.py) trae `MonitorDeDeriva`: guarda los últimos 300 viajes que recibió el servicio y calcula el PSI de `distancia_km` y de `zona_origen` contra la referencia que guarda `entrenar.py` (`referencia_deriva.json`), con el umbral de 0.15. Los pasos 1 a 3 tienen `TODO` (las proporciones numéricas, las categóricas y el PSI); los pasos 4 (guardar solo los últimos viajes) y 5 (el estado, con la alerta) solo tienen un comentario. Resuelve y corre `python comprobar.py` hasta que los cinco pasos digan `OK`. Después:

```
python entrenar.py
python simular_semanas.py
```

[`simular_semanas.py`](./starter/ejercicio2/simular_semanas.py) manda al servicio una semana normal, una de feriado y una del aumento, y muestra `/deriva` después de cada una (no lo modifiques).

**Respuesta 1:** ¿qué dijo `/deriva` después de cada semana? ¿Alguna alerta te sorprendió, o te faltó?

Normal: `{'distancia_km': 0.0534, 'zona_origen': 0.0546}`, sin alerta. Feriado: `{'distancia_km': 0.258, 'zona_origen': 0.2211}`, alerta. Aumento: `{'distancia_km': 0.0578, 'zona_origen': 0.0477}`, sin alerta (las tres con 300 viajes en la ventana). No me sorprendió ninguna: la del feriado es deriva de datos que el monitor ve, y la del aumento no podía verla porque los viajes son iguales a los normales; lo que cambió es la tarifa.

**Respuesta 2:** la alerta del monitor no dijo nada en la semana del aumento, que es la que más empeora el modelo. ¿Qué alerta de la sesión pasada sí la habría visto, y por qué tarda más?

La del MAE por semana de la Semana 13 (`desempeno.py`: une cada predicción con la tarifa cobrada), que pasó de 1.18 a 4.29 en la semana del aumento. Tarda más porque necesita la verdad: la tarifa cobrada existe recién al terminar cada viaje, y el error se juzga con la semana completa (una semana de viajes para que el MAE sea estable). El monitor de deriva, en cambio, mira solo la entrada, que está en la petición.

**Respuesta 3:** escribe la regla que usaría el equipo para decidir, con las dos alertas (la de deriva de este ejercicio y la del MAE de la sesión pasada), si lo que pasa es deriva de datos, deriva conceptual o nada. ¿Qué haría en cada caso?

Cada semana, con las dos alertas:

| Deriva (PSI > 0.15) | MAE semanal > 1.5 × 1.17 | Diagnóstico | Qué hace el equipo |
|---|---|---|---|
| Sí | No | Deriva de datos que no daña | Revisa que los datos estén bien (que no sea un error de la app), deja el modelo y actualiza la referencia si el cambio es permanente |
| Sí | Sí | Deriva de datos que daña | Reentrena con datos recientes que incluyan la zona nueva de la distribución |
| No | Sí | Deriva conceptual | Reentrena con las tarifas cobradas después del cambio (y, mientras tanto, corrige o apaga la estimación); no sirve agregar más datos viejos |
| No | No | Nada | Nada |

La alerta de deriva llega antes (con la petición); la del MAE confirma, una semana después, si hubo daño.

**Si terminas antes:** el monitor mira solo dos features. Inventa una semana con deriva de datos que este monitor no vería. ¿Empeoraría el modelo?

Una semana con mucho más pago en efectivo, o con viajes de madrugada en vez de hora pico (por ejemplo, una semana de fiestas nocturnas), con las mismas zonas de origen y distancias: el monitor solo mira `distancia_km` y `zona_origen`, así que el PSI no se movería. El efectivo no empeoraría el modelo (el método de pago casi no cambia la tarifa). Las horas sí podrían, si de noche cambian los tiempos de viaje para la misma distancia; ahí el MAE lo mostraría una semana después.

## Ejercicio 3: la deriva de tu proyecto

Usa tu proyecto en [`psets/proyecto/`](../../psets/README.md) y el servicio instrumentado de la sesión pasada. Esta vez no hay plantilla.

### Entregable 1: la simulación, en `monitoreo/`

Un notebook o un script que, con tus datos de prueba:

- mida el PSI de al menos dos de tus features en ventanas normales (del tamaño de lo que recibe tu servicio en un período), para saber cuánto se mueve sin que nada cambie;
- simule una deriva de datos y una deriva conceptual que tengan sentido en tu problema, y mida el PSI y tu métrica de la Semana 11 en cada una;
- elija el umbral de la alerta con esos números, y guarde la referencia que necesita el servicio.

### Entregable 2: la alerta, en el servicio

Un monitor de deriva en tu servicio (puedes adaptar `deriva.py`) con una ruta que diga el PSI de la ventana actual y si hay alerta, y una prueba en `servicio/test_api.py` que compruebe que la alerta se enciende con una ventana alejada de la referencia.

### Entregable 3: `docs/monitoreo.md`

Agrega la sección **Deriva**: la tabla de la simulación, el umbral elegido y por qué, y qué deriva no detecta tu alerta.

**En tu proyecto, ¿qué deriva de datos es la más probable, y empeoraría tu modelo? ¿Y qué deriva conceptual?**

Deriva de datos más probable: un cambio en cómo el ECU 911 registra o consolida las emergencias, que cambia los conteos de todos los cantones a la vez (en octubre de 2026 la OBT completa llegó con +60% de volumen diario), o que un cantón deje de llegar en la ingesta. Sí empeora: en la simulación (`psets/proyecto/monitoreo/deriva_proyecto.ipynb`), un registro +30% lleva el PSI de `n_emergencias` a 0.313 y el costo de 56.7 a 217.9 por 100 cantón-días, porque el P90 de entrenamiento queda viejo y casi todos los días pasan a ser "picos". Deriva conceptual: los picos pasan a depender de cosas que la historia de 28 días no anticipa (lluvias, paros, un cambio en el protocolo de despacho). Con el 100% de los picos impredecibles, el PSI no se mueve (0.068) y el costo sube a 60.5, casi el de no tener modelo (63.7). Umbral elegido: PSI > 0.2 (0 falsas alarmas en 57 ventanas normales, máximo 0.171). Tabla y detalle en [`psets/proyecto/docs/monitoreo.md`](../../psets/proyecto/docs/monitoreo.md), sección **Deriva**; el monitor está en `servicio/deriva.py` y `/deriva`, con la prueba `test_deriva_se_enciende_con_ventana_alejada`.

**Si tu alerta de deriva se enciende y tu métrica de desempeño no cambia, ¿qué haces?**

Primero reviso la ingesta: en este proyecto, un PSI alto con el desempeño igual casi siempre es un problema de datos (un cantón que no llegó, un mes cargado dos veces, un cambio de formato), y eso se arregla en los datos, no en el modelo. Si los datos están bien, la deriva no está dañando: no reentreno, actualizo la referencia del monitor con el período nuevo para que no siga alertando, y sigo mirando el costo de los meses siguientes, porque la verdad llega ~30 días tarde y el daño podría aparecer después.

## Antes de la próxima sesión

**Lectura:** ["How to Effectively Communicate Results to Stakeholders As a Data Scientist"](https://medium.com/@sahin.samia/how-to-effectively-communicate-results-to-stakeholders-as-a-data-scientist-711e88dd464f), Sahin Samia.

En las últimas cuatro sesiones construiste un servicio, un registro, métricas y alertas, con PSI, MAE, p95 y recall. ¿Qué cambia entre explicarle tu proyecto a otro científico de datos y a quien paga la factura? Escribe la primera oración que le dirías a cada uno.

Al científico de datos le hablo del método y de la evidencia; a quien paga, de la decisión que el modelo le permite tomar y de lo que gana o arriesga, en su unidad (dinero, casos, tiempo), sin jerga. Para un científico de datos: "Un gradient boosting con rezagos de 28 días anticipa a 3 días los picos de emergencias por cantón con AP 0.141 en validación temporal, el doble de la línea base." Para quien paga: "Con 3 días de anticipación, las alertas avisaron 76 de los 270 días críticos del último año, y cada mes compensan los turnos extra que piden de más."
