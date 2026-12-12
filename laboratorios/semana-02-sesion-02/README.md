# Semana 2, Sesión 2: Diseño de proyectos, viabilidad, riesgos y gestión de expectativas

> Objetivo de la sesión: evaluar la viabilidad técnica y de negocio de tu proyecto propio, e identificar al menos dos riesgos que podrían invalidar tus supuestos, antes de invertir en su desarrollo.

**Lectura previa de esta sesión:** ["Assessing the Feasibility of Research and Data Science Projects"](https://towardsdatascience.com/assessing-the-feasibility-of-research-and-data-science-projects-dcd8fe3215ae/), Towards Data Science.

**Referencia de esta sesión:** Designing Machine Learning Systems, Capítulo 2 (Chip Huyen).

## Antes de empezar

Antes de la sesión, responde por tu cuenta a partir de la lectura previa:

**¿Qué es el ORA Score y qué dos probabilidades combina?**

Es una forma de puntuar un proyecto antes de empezarlo, para compararlo con otros. Combina dos probabilidades: la de éxito técnico, P(T) (¿se puede construir?), y la de éxito de negocio, P(C) (¿alguien lo va a usar y va a valer la pena?). Es la idea del canvas de esta sesión: P(S) = P(T) × P(C).

**¿Por qué evaluar solo la viabilidad técnica no alcanza para aprobar un proyecto?**

Porque las dos probabilidades se multiplican. Con P(T) = 0.9 y P(C) = 0.1, el proyecto tiene 9% de probabilidad de éxito: un modelo excelente que nadie usa vale cero. La viabilidad técnica dice si se puede hacer, no si cambia una decisión.

## Ejercicio 1: un filtro de spam

Enunciado: un servicio de correo quiere reducir el spam que llega a la bandeja de entrada de sus usuarios.

**Respuesta 1, antes de ver la solución:** con lo que sabes de viabilidad técnica y de negocio, ¿qué predicción y qué datos usarías aquí?

Predecir, para cada correo que llega, la probabilidad de que sea spam. Datos: texto, enlaces, remitente y dominio de correos pasados, con la etiqueta que ponen los usuarios al marcar o rescatar un correo. Técnicamente es muy viable, porque hay millones de ejemplos, y la acción (mover a la carpeta de spam) es automática y barata.

**Respuesta 2:** aunque este proyecto parece sencillo y viable, ¿qué riesgo le pondrías?

Que bloquee correos legítimos sin que nadie lo note: una factura o una oferta de trabajo en spam cuesta más que diez mensajes molestos. El segundo es que quien manda spam se adapta y el modelo envejece.

**La formulación completa, tal como la resuelvo yo:**

- Viabilidad técnica: alta. La predicción es concreta, hay datos y etiquetas de sobra y métodos conocidos.
- Viabilidad de negocio: alta. La acción es automática y el resultado se mide en spam reportado y correos rescatados.
- Riesgo 1, rompe el supuesto de que un error cuesta poco: los falsos positivos. Se controla exigiendo precisión muy alta y dejando la carpeta de spam a la vista.
- Riesgo 2, rompe el supuesto de que el futuro se parece al entrenamiento: los mensajes cambian. Se controla con monitoreo y reentrenamiento.

## Ejercicio 2: una cadena de clínicas dentales

Enunciado: una cadena de clínicas dentales quiere que un sistema recomiende automáticamente qué tratamiento ofrecer a cada paciente, a partir de su historial.

**Respuesta 1, antes de ver la solución:** comparado con el filtro de spam del Ejercicio 1, ¿qué esperas que sea más difícil de conseguir en este caso?

La etiqueta y la confianza. "Spam" lo marca el usuario en un clic; "el tratamiento correcto" depende del criterio de cada dentista, tarda meses en saberse y a veces nunca se sabe. Los historiales están en texto libre, son datos de salud con protección legal, y un error afecta a un paciente. Además, el dentista tiene que aceptar la recomendación.

**Respuesta 2:** ¿qué podría salir mal con la forma en que se entrenó este sistema, si solo se probó en una sucursal?

Que aprenda las costumbres de esa sucursal y no la odontología: sus equipos, los tratamientos que prefieren sus dentistas, el tipo de pacientes del barrio. En otra sucursal recomendaría mal con la misma seguridad, y la prueba original no lo habría mostrado.

**La formulación completa, tal como la resuelvo yo:**

- Viabilidad técnica: media o baja. La predicción se puede definir (qué tratamiento funcionó en pacientes parecidos), pero los datos son pocos, desordenados y sin una etiqueta confiable.
- Viabilidad de negocio: incierta. La acción existe, pero el dentista decide, y si no confía no la usa.
- Riesgo 1, rompe el supuesto de que una sucursal representa a todas: falla de generalización. Se verifica probando en sucursales que no estuvieron en el entrenamiento.
- Riesgo 2, rompe el supuesto de que el historial muestra el mejor tratamiento: muestra el que se hizo, incluso si se eligió por costo. Se verifica con una revisión de casos por varios dentistas.

## Durante la discusión socrática: el caso IBM Watson for Oncology y Stitch Fix

**Pregunta de apertura:** ¿a cuál de los dos casos (Watson o Stitch Fix) se parece más el riesgo de generalización que identificaste en el Ejercicio 2?

A Watson for Oncology. Se entrenó con el criterio de un solo centro y después se ofreció a hospitales de otros países, con otros pacientes y otros tratamientos disponibles. Es lo mismo que entrenar en una sucursal y desplegar en todas. Stitch Fix se parece menos: sus recomendaciones pasan por un estilista, y cada envío devuelto le da una etiqueta nueva de sus propios clientes.

**Tu voto** (A, B, C o D):

Sin letra: las opciones se proyectaron en clase y no están en este README. En palabras: lo que separa los dos casos es la viabilidad de negocio y la retroalimentación, no la calidad del algoritmo.

**Tu razonamiento:**

Stitch Fix definió quién usa la predicción (el estilista), qué hace con ella y cómo se entera de si acertó (la prenda se queda o vuelve). Watson daba una recomendación que el médico ya conocía o con la que no estaba de acuerdo, y no tenía una forma rápida de aprender del resultado.

**Después de discutir en pareja, ¿cambiaste de voto? ¿Por qué?**

No tengo anotada una discusión en pareja. Cambiaría de posición si Watson hubiera fallado también en el hospital donde se entrenó: ahí el problema principal sería técnico.

## Ejercicio 3: tu propio proyecto

Usa exactamente el mismo formato de los Ejercicios 1 y 2, aplicado a tu proyecto propio. No hay una respuesta ya construida esta vez.

### Paso 1: premortem cruzado en pareja (6 minutos)

Hazle a tu compañero, sobre su proyecto, exactamente esta pregunta, y anota lo que responda. Después, cambien de rol.

> "Estamos en la semana 16 del semestre. Tu proyecto no funcionó: nadie lo usa, o los resultados no fueron los esperados. ¿Qué fue lo que pasó?"

Respuesta de tu compañero sobre tu proyecto:

No tengo anotada la respuesta de un compañero. Esta es la mía, contestando la misma pregunta sobre mi proyecto: estamos en la semana 16 y nadie usa las alertas. Se rompió el supuesto de que el histórico tiene señal en los cantones pequeños. En Nangaritza, con 2 emergencias por día, un día con 4 ya es "alta demanda", y eso es azar, no un patrón. El responsable recibió alertas que no se cumplían, dejó de leerlas, y cuando llegó una buena en un cantón grande tampoco la vio.

### Paso 2: Canvas de Viabilidad y Riesgos (6 minutos, individual)

Llena la plantilla completa: [`plantilla-canvas-viabilidad-riesgos.md`](./plantilla-canvas-viabilidad-riesgos.md). Copia el archivo con el nombre `canvas-<tu-nombre>.md` en esta misma carpeta antes de llenarlo. Si tu profesor pidió usar el tablero de Miro del curso en vez de este archivo, llena ahí las mismas siete secciones.

Incluye al menos dos riesgos, cada uno con el supuesto concreto que rompe (no una descripción genérica). Usa la respuesta del premortem del Paso 1 como punto de partida.

Mi canvas: [`canvas-santiago.md`](./canvas-santiago.md).

### Paso 3: intercambio final (3 minutos)

Intercambia tu canvas con tu pareja. Anota una pregunta o una duda sobre el suyo:

No tengo el canvas de un compañero a mano. La pregunta que haría sobre cualquiera, y que me hice sobre el mío: ¿qué persona, con nombre de cargo, recibe la predicción, y qué hace distinto esa misma mañana?

## Antes de la próxima sesión

El Canvas que llenaste hoy es la base directa del **PSet 1: Propuesta del proyecto y su ambiente** (ver `psets/pset-01/`), que se asigna al cierre de esta sesión.

Pregunta: si tu proyecto es viable y ya conoces sus riesgos principales, ¿por qué un notebook que funciona perfecto en mi laptop podría fallar por completo en la tuya?

Porque el notebook depende de cosas que no están escritas en él: la versión de Python y de cada librería, el sistema operativo, una variable de ambiente, un archivo en una ruta que solo existe en mi laptop, o una celda que corrí en otro orden. El código es el mismo, el ambiente no. Hay que declarar ese ambiente en un archivo y reconstruirlo igual en otra máquina.
