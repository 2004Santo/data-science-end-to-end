# Canvas de Viabilidad y Riesgos

**Ejercicio 3 del laboratorio de esta sesión, con el mismo formato de los Ejercicios 1 y 2 (filtro de spam, clínica dental).**

**Proyecto:** alerta de alta demanda de emergencias del ECU 911 por cantón
**Estudiante:** Santiago Rodríguez
**Fecha:** Semana 2, Sesión 2

Basado en el marco P(S) = P(T) × P(C) (Assessing the Feasibility of Research and Data Science Projects), el AI Canvas (Agrawal, Gans y Goldfarb) y el método premortem (Gary Klein). Llena las siete secciones. Sé específico: una respuesta vaga en cualquier sección invalida el análisis de viabilidad de esa sección.

## 1. Problema y usuario

En una frase: qué problema resuelve tu proyecto y para quién.

Los picos de emergencias llegan sin aviso a los cantones; el proyecto le avisa con 3 días de anticipación al responsable operativo del ECU 911, para que pueda reforzar turnos y coordinar antes.

## 2. Viabilidad técnica, parte 1: predicción

¿Qué necesitas predecir o estimar exactamente? Debe ser una salida concreta y medible, no el objetivo de negocio completo (ver diapositiva 4 y el Ejercicio 1, filtro de spam, diapositivas 8-9, de la presentación de esta sesión).

La probabilidad de que las emergencias de un cantón en el día t+3 superen su percentil 90 histórico para ese día de la semana, calculada al cerrar el día t. El resultado es un número entre 0 y 1 por cantón y por día.

## 3. Viabilidad técnica, parte 2: datos

¿Qué datos de entrada y de entrenamiento necesitas para esa predicción? Para cada uno, marca su estado real:

- [x] Ya existe y tengo acceso confirmado: histórico de emergencias del ECU 911 (Datos Abiertos Ecuador) y calendario de feriados
- [x] Existe pero todavía no tengo acceso confirmado: personal y unidades disponibles por centro zonal (faltaría un convenio con el ECU 911)
- [x] No existe todavía, hay que generarlo: la etiqueta de alta demanda, que se calcula a partir del histórico

- Histórico de emergencias: base pública del ECU 911, un archivo por mes desde julio de 2021, una fila por incidente. Acceso confirmado, sin clave.
- Feriados: calendario oficial, público.
- Etiqueta de alta demanda: no viene en la fuente. Se construye contando por cantón y día, con el percentil 90 calculado solo en el período de entrenamiento.
- Personal y unidades por centro: no son públicos. El proyecto funciona sin ellos, pero no puede decir cuántos recursos mover.

## 4. Viabilidad de negocio, parte 1: acción

¿Qué decisión o acción, hoy tomada de forma manual o por defecto, cambiaría si tuvieras esta predicción funcionando?

El refuerzo de turnos y la coordinación con Salud, Policía y Bomberos. Supongo que hoy se planifica con la experiencia y el calendario, y que se refuerza cuando el pico ya empezó. Con la alerta se revisaría antes una lista corta de cantones.

## 5. Viabilidad de negocio, parte 2: juicio

¿Quién, o qué regla, decide cómo actuar sobre la predicción? ¿En qué casos actúa el sistema solo, y en cuáles interviene un criterio humano?

Decide una persona: el responsable operativo del cantón. El sistema solo emite la alerta cuando la probabilidad pasa el umbral (0.70 como punto de partida, a ajustar en validación) y no mueve personal ni ambulancias. El responsable la compara con lo que el modelo no ve: un evento local, una vía cerrada, el personal disponible.

## 6. Viabilidad de negocio, parte 3: resultado

¿Cómo se mide si el resultado fue bueno? La métrica debe ser de negocio (lo que cambia para el usuario o la operación), no solo una métrica técnica del modelo.

Con la proporción de días de alta demanda que ocurrieron sin haber sido anticipados. La meta es bajarla al menos 10% frente a la regla estacional (promedio de las últimas cuatro ocurrencias del mismo día de la semana). También se cuentan las falsas alarmas por semana, porque de ellas depende que alguien siga leyendo las alertas.

## 7. Riesgos

A partir del premortem que hiciste con tu compañero (ver `README.md`, Paso 1), documenta al menos dos riesgos. Cada uno debe nombrar el supuesto concreto que rompe, no una descripción genérica.

**Riesgo 1**
- Supuesto que rompe: el histórico contiene señal suficiente para anticipar picos también en los cantones de poco volumen.
- Qué evidencia confirmaría o descartaría este riesgo: comparar el modelo con la regla estacional, separando los cantones por tamaño. Si en los pequeños el recall es casi cero, el riesgo se confirma.
- Qué tan grave sería si ocurre: alta. Son los cantones con menos recursos, y una alerta que no llega ahí cuesta más. Respuesta: limitar el proyecto a los cantones con historia suficiente y decirlo de forma explícita.

**Riesgo 2**
- Supuesto que rompe: el responsable operativo tolera las falsas alarmas y puede hacer algo con 3 días de aviso.
- Qué evidencia confirmaría o descartaría este riesgo: entrevistas con responsables, y una simulación de cuántas alertas por semana recibiría cada cantón con distintos umbrales.
- Qué tan grave sería si ocurre: alta. Si deja de leer las alertas, el modelo no sirve aunque acierte. Respuesta: subir el umbral, aunque se pierdan algunos picos, y priorizar las alertas de mayor probabilidad.
