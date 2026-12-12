# Semana 2, Sesión 1: Formulación de problemas de negocio y métricas de éxito

> Objetivo: traducir el problema de negocio de tu proyecto propio en un problema de ciencia de datos con una métrica de éxito medible y un criterio de decisión explícito.

**Lectura previa de esta sesión:** ["Data Science: How to Frame the Business Problems as Machine-Learning Problems (Part I)"](https://vinaysays.medium.com/data-science-how-to-frame-the-business-problems-as-machine-learning-problems-part-i-f4c71993f147), Vinay Roy.

**Referencia de esta sesión:** Designing Machine Learning Systems, Capítulo 2 (Chip Huyen).

## Antes de empezar

Lectura:

**¿Qué pasos sugiere el artículo antes de convertir un problema de negocio en un proyecto de machine learning?**

Empezar por el negocio y no por el modelo: entender qué objetivo se persigue y quién tiene el problema, separar ese objetivo en decisiones concretas, preguntar qué se haría distinto con una predicción, definir con qué métrica se mide el éxito y revisar si hay datos. Solo entonces se elige el tipo de problema (clasificación, regresión) y se compara contra una solución sencilla.

**¿Por qué, según el artículo, a veces conviene preferir una solución basada en reglas simples en vez de un modelo?**

Porque una regla se construye en días, se entiende, se explica y se corrige fácilmente, y no necesita datos de entrenamiento ni monitoreo. Si resuelve casi todo el problema, el modelo agrega costo sin agregar valor. También sirve de línea base: si el modelo no le gana a la regla, no se justifica.

## Ejercicio 1: un servicio de streaming

Enunciado: un servicio de streaming quiere reducir cuántos usuarios cancelan su suscripción cada mes.

**Respuesta 1, antes de ver la solución:** ¿qué predicción concreta usarías aquí, en una sola frase?

La probabilidad de que un usuario activo hoy cancele su suscripción en los próximos 30 días.

**Respuesta 2:** si el umbral de decisión bajara de 70% a 30%, ¿a cuántos más usuarios se contactaría, y qué le pasaría al costo del equipo de retención?

A todos los que tienen un riesgo entre 30% y 70%, además de los que ya se contactaban. El enunciado no da la distribución, así que no hay un número exacto, pero como la mayoría de usuarios tiene riesgo bajo o medio, el grupo puede crecer varias veces. El costo del equipo de retención sube en la misma proporción y el rendimiento por contacto baja: se gasta en muchos que no iban a cancelar. A cambio se escapan menos cancelaciones.

**La formulación completa, tal como la resuelvo yo:**

- Predicción: probabilidad de cancelar en los próximos 30 días, por usuario, una vez por semana.
- Datos: horas de uso, días desde la última sesión, antigüedad, plan, fallas de pago, reclamos, y si canceló después (la etiqueta, que ya existe en facturación).
- Métrica de éxito: tasa de cancelación mensual de los usuarios contactados frente a un grupo de control elegido al azar que no se contacta.
- Umbral: 70%, porque cada contacto cuesta y el equipo tiene capacidad limitada. Si una cancelación cuesta mucho más que una llamada, conviene bajarlo.

## Ejercicio 2: una universidad

Enunciado: una universidad quiere identificar a qué estudiantes ofrecerles tutoría académica antes de que abandonen la carrera.

**Respuesta 1, antes de ver la solución:** ¿qué dato hace falta aquí que no estaba disponible en el Ejercicio 1?

Saber quién abandonó, que no se registra con la claridad de una cancelación: el estudiante deja de matricularse y la universidad se entera un semestre después. También faltan señales propias del caso, como notas, asistencia y situación económica, repartidas en sistemas distintos y más sensibles que el uso de una plataforma.

**Respuesta 2:** si el umbral de decisión fuera 90% en vez de 60%, ¿qué tipo de estudiante se quedaría sin tutoría que sí la necesitaba?

El de riesgo medio alto, entre 60% y 90%: quien empieza a bajar notas o a faltar, pero todavía no muestra señales extremas. Es justo a quien más le sirve la tutoría, porque aún hay tiempo. Con 90% solo se llega a casos casi perdidos.

**La formulación completa, tal como la resuelvo yo:**

- Predicción: probabilidad de que un estudiante no se matricule el siguiente semestre, calculada a la mitad del semestre actual.
- Datos: notas parciales, asistencia, créditos perdidos, beca, uso de la plataforma, y el historial de matrículas para construir la etiqueta.
- Métrica de éxito: tasa de permanencia de quienes recibieron tutoría frente a estudiantes con riesgo parecido que no la recibieron.
- Umbral: 60%, más bajo que en el Ejercicio 1: una tutoría de más cuesta unas horas, y un abandono no detectado cuesta una carrera.

## Durante el ConcepTest

**Tu voto** (A, B o C):

Sin letra: las opciones se proyectaron en clase y no están en este README. En palabras: un problema bien formulado nombra una predicción concreta y medible, la acción que dispara y el costo de cada error; un objetivo general como "mejorar el servicio" no alcanza.

**Tu razonamiento:**

Sin la acción no se puede elegir el umbral, y sin el umbral la predicción no cambia nada. El umbral no es una propiedad del modelo: sale de comparar cuánto cuesta una falsa alarma y cuánto un caso no detectado.

**Después de discutir en pareja, ¿cambiaste de voto? ¿Por qué?**

No tengo anotada una discusión en pareja. Cambiaría de posición ante un caso en que la predicción valga por sí sola, sin una acción asociada, y no encuentro uno.

## Ejercicio 3: tu propio proyecto

Usa exactamente el mismo formato de los Ejercicios 1 y 2, aplicado a tu proyecto. No hay una respuesta ya construida esta vez: defiende tu elección de umbral con una razón de negocio concreta.

**Respuesta:** ¿qué necesitas predecir exactamente? Debe ser un evento o valor concreto y medible, no el objetivo de negocio completo.

Si un cantón del Ecuador tendrá una demanda inusualmente alta de emergencias del ECU 911 dentro de 3 días. Al cerrar el día t, el modelo da la probabilidad de que el conteo de emergencias del cantón en t+3 supere su percentil 90 para ese día de la semana.

**Datos:** ¿qué datos necesitas para esa predicción? ¿Existen ya, o hay que conseguirlos?

El conteo diario de emergencias por cantón y el calendario de feriados. Existen: el ECU 911 publica su base en Datos Abiertos Ecuador, un archivo por mes desde julio de 2021, con una fila por incidente. La etiqueta no viene hecha: se construye contando por cantón y día, y comparando contra el percentil 90 calculado solo con el período de entrenamiento. En los laboratorios uso una muestra de 10 cantones.

**Métrica de éxito:** ¿cómo medirás si el proyecto funcionó? Debe ser verificable con datos existentes, idealmente con un punto de comparación (grupo de control o línea base).

Reducir al menos 10% los días de alta demanda que ocurren sin haber sido anticipados, frente a un baseline estacional: el promedio de las últimas cuatro ocurrencias del mismo día de la semana. Se verifica con datos que ya existen, dejando los meses más recientes como prueba.

**Umbral de decisión:** ¿en qué punto esa predicción se convierte en una acción? ¿Por qué ese punto y no otro? Nombra qué tipo de error (falsa alarma o caso no detectado) es cuesta más caro a tu proyecto.

El punto de partida de la propuesta fue 0.70, para no llenar de alertas al responsable operativo. El error más caro es el caso no detectado: un pico sin anticipar deja al cantón sin refuerzo, mientras una falsa alarma cuesta revisar un turno. Con un pico no detectado valorado en 10 veces una falsa alarma, el umbral tiene que ser mucho más bajo: la validación de la Semana 11 lo llevó a 0.1. El modelo solo avisa; la decisión es de una persona.


## Antes de la próxima sesión

Pregunta: ya tienes una predicción concreta y una métrica medible, ¿pero es realista conseguir esos datos, y hay evidencia de que el negocio va a actuar sobre esa predicción?

Los datos sí: son públicos y se descargan sin permiso. La acción es la parte débil. Supongo que el responsable operativo puede mover turnos con 3 días de aviso, pero no tengo evidencia de un centro zonal que lo confirme. Antes de invertir más hay que preguntarlo: qué decisiones se pueden adelantar, con cuánta anticipación y cuántas alertas por semana alguien está dispuesto a revisar.
