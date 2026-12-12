# Semana 14, Sesión 2: Comunicación técnica y ejecutiva de los resultados

> Objetivo de la sesión: adaptar la presentación de los resultados y limitaciones de tu proyecto a una audiencia técnica y a una audiencia ejecutiva.

**Lectura previa de esta sesión:** ["How to Effectively Communicate Results to Stakeholders As a Data Scientist"](https://medium.com/@sahin.samia/how-to-effectively-communicate-results-to-stakeholders-as-a-data-scientist-711e88dd464f), Sahin Samia.

**Referencia de esta sesión:** *Designing Machine Learning Systems*, Cap. 11: The Human Side of Machine Learning.

## Requisitos antes de esta sesión

Nada nuevo que instalar. Hoy se escribe más de lo que se programa: los dos scripts preparan los números y los gráficos, y el trabajo es decidir qué se dice a quién.

## Antes de empezar

A partir de la lectura previa:

**Según el artículo, ¿qué hay que saber de la audiencia antes de preparar la presentación? ¿Qué recomienda hacer con la jerga técnica?**

Hay que saber quién es la audiencia: su formación y cuánto sabe de datos, qué decisión tiene que tomar con lo que le presento, qué le importa (dinero, tiempo, riesgo, clientes) y cuánto tiempo y atención tiene. Con eso se elige qué contar y en qué nivel de detalle. Con la jerga recomienda evitarla o traducirla: hablar en el lenguaje y las unidades de la audiencia, explicar los conceptos técnicos con palabras simples o analogías, y llevar el método al apéndice para quien lo pida.

**¿Qué lugar le da el artículo a las limitaciones y a la incertidumbre de los resultados?**

Un lugar visible, no escondido: presentar las limitaciones y la incertidumbre de forma clara y honesta (supuestos, calidad de los datos, márgenes de error, lo que el modelo no hace) junto con los resultados, porque eso construye confianza y evita que se tomen decisiones creyendo que el resultado es más seguro de lo que es. Explicadas en términos de qué significan para la decisión, no como una lista técnica.

## Pregunta de apertura

¿Qué cambia entre explicarle tu proyecto a otro científico de datos y a quien paga la factura? Escribe la primera oración que le dirías a cada uno.

Un gradient boosting con los conteos de los últimos 28 días anticipa a t+3 los días sobre el P90 de cada cantón con AP 0.141 en una prueba temporal (la línea base, 0.064), y baja el costo de 63.68 a 56.70 por 100 cantón-días, aunque en 5 de 14 meses de producción simulada costó más que no tenerlo.

Con 3 días de anticipación, las alertas avisaron 76 de los 270 días de demanda crítica del último año en 10 cantones; recomendamos seguir usándolas como apoyo y revisarlas cada mes, porque en los cantones rurales casi no funcionan.

## Ejercicio 1: noviembre, para dos audiencias

Carpeta: [`starter/ejercicio1/`](./starter/ejercicio1/). [`tarifas_noviembre.csv`](./starter/ejercicio1/tarifas_noviembre.csv) tiene los 1156 viajes de noviembre del monitoreo de la Semana 13: la tarifa estimada por la versión 1, la cobrada y si el viaje tenía tarifa fija. [`graficos_tarifa.py`](./starter/ejercicio1/graficos_tarifa.py) calcula el resumen por semana y dibuja dos gráficos con los mismos datos, `grafico_tecnico.png` y `grafico_ejecutivo.png`. Los 3 `TODO`: el resumen, el gráfico técnico y el gráfico ejecutivo.

```
python graficos_tarifa.py
```

**Respuesta 1 (TODO 1):** el MAE pasó de 1.18 a 4.29. Antes de calcularlo: ¿qué número de la tabla le dirías a la gerente de operaciones, que nunca oyó hablar del MAE?

El porcentaje de pasajeros que pagan más de 20% sobre la tarifa que les mostramos: pasó de 2.7% y 6.0% en las dos primeras semanas a 47.1% y 46.4% desde el 16 de noviembre. Es lo que la gerente vive (reclamos de pasajeros), y se entiende sin saber qué es un error absoluto. Como segundo número, la diferencia promedio: desde el 16, cada pasajero paga en promedio 4.23 dólares más de lo que le mostramos (antes, 0.16 y -0.07).

**Respuesta 2 (TODO 2 y 3):** los dos gráficos usan los mismos viajes. Haz una lista de todo lo que cambia entre uno y otro: la métrica, el título, la cantidad de series, los colores.

| | Técnico | Ejecutivo |
|---|---|---|
| Métrica | MAE en dólares (error absoluto promedio) | % de pasajeros que pagan más de 20% sobre lo estimado |
| Título | Qué se mide: "MAE semanal de la versión 1 por tipo de tarifa, noviembre 2026" | La conclusión: "Desde el 16 de noviembre, 1 de cada 2 pasajeros paga más de 20% sobre la tarifa que le mostramos" |
| Series | Dos (taxímetro y tarifa fija), barras agrupadas | Una sola |
| Referencia | Línea punteada con el MAE de prueba (1.17) y leyenda | Ninguna; el valor encima de cada barra (3%, 6%, 47%, 46%) |
| Colores | Uno por tipo de tarifa (azul y gris), para comparar | Gris las semanas normales, rojo las dos últimas, para señalar el problema |
| Ejes | "MAE (dólares)", "Semana (lunes)" | "% de pasajeros", "Semana de noviembre"; sin bordes de más |

**Respuesta 3:** escribe las dos diapositivas. Cada una tiene un título que es una oración completa, el gráfico y como máximo cuatro líneas.

**Diapositiva técnica** (para el equipo de datos):

El MAE de la versión 1 se triplicó desde el 16 de noviembre, y el aumento viene solo de los viajes con taxímetro

- Qué se midió: MAE semanal de las 1156 tarifas de noviembre (versión 1), uniendo cada predicción con la tarifa cobrada, separado por tipo de tarifa.
- Resultado: taxímetro 1.30 y 1.41 las dos primeras semanas, 4.75 y 4.62 desde el 16; tarifa fija estable (0.22 a 0.44). MAE total de 1.18 a 4.29 (3.7 veces el de prueba, 1.17).
- Conclusión: deriva conceptual (cambió la tarifa por km, no los viajes); hay que reentrenar con tarifas posteriores al 16.
- Limitación: solo dos semanas con el cambio (547 viajes), y no sabemos si el aumento es definitivo ni de cuánto es.

**Diapositiva ejecutiva** (para la gerente de operaciones):

Desde el 16 de noviembre, 1 de cada 2 pasajeros paga más de 20% sobre la tarifa que le mostramos

- Qué pasó: la tarifa de taxímetro subió y la app sigue mostrando la estimación vieja; antes del 16, solo 3 a 6 de cada 100 pasajeros pagaban de más.
- Qué cuesta: en dos semanas, 547 viajes se cobraron en total 2305 dólares por encima de lo mostrado (4.2 por viaje): reclamos y pasajeros que dejan de confiar en el precio.
- Qué recomendamos: actualizar el modelo con los viajes cobrados desde el 16, esta semana, y mientras tanto avisar en la app que la tarifa puede ser mayor.
- Qué necesitamos de ella: confirmar si el aumento de tarifa es definitivo y su monto, y aprobar la actualización.

## Durante el ConcepTest

**Tu voto, antes de discutir en pareja** (A, B, C o D):

Sin letra: las opciones se proyectaron en clase y no están en este README. En palabras: se comunica la conclusión y la decisión que se pide, en las unidades de quien escucha; la métrica técnica la sostiene, no la reemplaza.

**Tu razonamiento:**

"El MAE subió de 1.18 a 4.29" le sirve al equipo de datos. A la gerente le sirve "1 de cada 2 pasajeros paga más de 20% sobre lo que le mostramos", porque con eso decide. El número es el mismo; cambia qué se puede hacer con él. Las limitaciones van en las dos versiones.

**Después de discutir en pareja, ¿cambiaste de voto? ¿Por qué?**

No tengo anotada una discusión en pareja. Cambiaría de posición si la audiencia fuera la que va a corregir el modelo: ahí el detalle técnico va primero.

## Ejercicio 2: el fraude, en dólares

Solo o en pareja. Carpeta: [`starter/ejercicio2/`](./starter/ejercicio2/). El reporte técnico de la Semana 13 decía que el recall de la semana del 16 cayó de 0.74 a 0.28. [`costos_fraude.py`](./starter/ejercicio2/costos_fraude.py) lo traduce a dólares con los costos de la Semana 11 (40 por fraude no detectado, 3 por revisar un pago legítimo). Los pasos 1 a 3 tienen `TODO`: los errores por semana, su costo y el costo de una semana normal. Los pasos 4 (la oración para la gerencia) y 5 (lo que cuesta un mes así) solo tienen un comentario. Resuelve y corre `python comprobar.py` hasta que los cinco pasos digan `OK`; después, `python costos_fraude.py`.

**Respuesta 1:** ¿qué oración te dio el paso 4? ¿Qué le falta para que la gerente pueda decidir algo?

"La semana del 2026-11-16, el fraude que no detectamos y las revisiones costaron 2359 dolares, 2.7 veces una semana normal." Le falta lo que la gerente necesita para decidir: por qué pasó (el modelo dejó de reconocer un tipo de fraude), si sigue pasando (la semana del 23 todavía no está completa, pero ya va en 1717 dólares), qué se recomienda hacer y cuánto cuesta no hacerlo (5968 dólares más por mes), y qué decisión se le pide a ella.

**Respuesta 2:** escribe el mensaje ejecutivo completo, en cinco oraciones como máximo: qué pasó, cuánto cuesta, qué recomiendan, qué necesitan y qué riesgo queda.

La semana del 16 de noviembre, el fraude que no detectamos y las revisiones nos costaron 2359 dólares, 2.7 veces una semana normal (867), porque el sistema dejó de reconocer la mayoría de los fraudes: detectó 21 de 76. Si sigue así, un mes nos cuesta unos 5968 dólares más que uno normal. Recomendamos reentrenar el modelo esta semana con los fraudes confirmados de noviembre y, mientras tanto, revisar a mano los pagos de tarjetas nuevas con intentos fallidos. Necesitamos su aprobación para el reentrenamiento y un revisor más durante dos semanas. El riesgo que queda: los fraudes de la semana del 23 todavía se están confirmando, así que el costo real de noviembre puede ser mayor.

**Respuesta 3:** el costo de 40 dólares por fraude no detectado es una suposición de la Semana 11. ¿Dónde lo dirías, en el mensaje ejecutivo o en el técnico? ¿Qué pasa con tu recomendación si el costo real fuera la mitad?

En el técnico, como supuesto explícito del cálculo (junto con el de 3 dólares por revisión); en el ejecutivo, como una nota de una línea ("suponiendo 40 dólares por fraude no detectado"), porque la cifra en dólares depende de él. Si fuera la mitad (20 dólares), la semana del 16 costaría 1259 dólares contra 507 de una normal: 2.5 veces y unos 3008 dólares más por mes, en vez de 5968. La recomendación no cambia (el recall cayó igual y la semana sigue costando más del doble), pero baja la urgencia y el gasto que se justifica en la solución, como el revisor extra.

## Ejercicio 3: los resultados de tu proyecto, dos veces

Usa tu proyecto en [`psets/proyecto/`](../../psets/README.md). Esta vez no hay plantilla.

### Entregable 1: `docs/resultados_tecnico.pdf`

Una diapositiva para otra persona del equipo de datos: el modelo y la línea base, la métrica de la Semana 11 con su esquema de validación, lo que mostró el monitoreo y las limitaciones, con los números.

### Entregable 2: `docs/resultados_ejecutivo.pdf`

La misma diapositiva para quien decide si se usa el modelo: un título que dice la conclusión, el resultado en la unidad de quien decide (dinero, tiempo, casos), qué recomiendan, qué necesitan y qué no hace el modelo. Sin el nombre del algoritmo ni de la métrica.

Puedes armar las dos diapositivas en lo que prefieras (Google Slides, PowerPoint, Markdown exportado) y guardarlas en PDF.

**¿Qué número de tu proyecto usaste en la versión ejecutiva que no aparece en la técnica? ¿De dónde salió?**

El número de 21 refuerzos de turno ahorrados por mes (y los 33 avisos de más por mes). No está en la técnica, que habla de costo por 100 cantón-días y de AP: sale de traducir la diferencia de costo de la prueba a la unidad de quien decide. La diferencia es 63.68 − 56.70 = 6.98 por 100 cantón-días; en los 4240 cantón-días de la prueba son unas 296 unidades en 14 meses, unas 21 por mes; y como una falsa alarma (un refuerzo de turno innecesario) vale 1 y un pico sin aviso vale 10, una unidad equivale a un refuerzo de turno. Los 33 avisos de más son las 464 falsas alarmas entre 14 meses. Diapositivas: [`psets/proyecto/docs/resultados_tecnico.pdf`](../../psets/proyecto/docs/resultados_tecnico.pdf) y [`resultados_ejecutivo.pdf`](../../psets/proyecto/docs/resultados_ejecutivo.pdf), generadas con `docs/generar_diapositivas.py`.

**¿Qué limitación dejaste en las dos versiones, y cómo la dijiste en cada una?**

Que en los cantones rurales el modelo casi no anticipa los picos. En la técnica: "Recall < 0.14 en cantones rurales (Nangaritza 0.05, Tulcán 0.08)". En la ejecutiva, en "Lo que no hace": "casi no funciona en Nangaritza, Tulcán ni Montalvo", y en el título: "casi no sirven en los cantones rurales". También la de los días críticos sin aviso: en la técnica como recall 0.281; en la ejecutiva como "7 de cada 10 llegan sin aviso".

## Antes de la próxima sesión

**Lectura:** ["AI Model Lifecycle Management: From Development to Decommissioning"](https://blog.cognitiveview.com/ai-model-lifecycle-management-from-development-to-decommissioning/), CognitiveView.

Hoy escribiste "qué no hace el modelo" en una diapositiva. Ahora imagina que sí lo hace mal: ¿bajo qué condición apagarías el modelo de tu proyecto, y quién tendría que enterarse?

Lo apagaría si, en promedio de tres meses seguidos, las alertas cuestan lo mismo o más que no tenerlas (costo por 100 cantón-días con el modelo ≥ sin modelo, con FN = 10 y FP = 1): en ese punto solo agregan turnos de más sin anticipar picos, y los responsables dejan de confiar en ellas. Tendrían que enterarse la coordinación operativa del ECU 911 (que decide apagarlo), los responsables de cada cantón que reciben las alertas (que vuelven a planificar como antes, desde una fecha) y quien financia el proyecto. Con la simulación de producción, esa condición se cumple justo en agosto de 2026 (50.18 contra 50.18).
