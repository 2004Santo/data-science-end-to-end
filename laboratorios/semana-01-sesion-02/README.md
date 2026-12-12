# Semana 1, Sesión 2: Ciclo de vida de un proyecto de ciencia de datos

> Objetivo: describir las fases del ciclo de vida de un sistema de ciencia de datos y ubicar, en un caso real, en qué fase se originó una falla del proyecto.

**Lectura previa de esta sesión:** ["Machine Learning vs Traditional Software Development"](https://billcrichmond.medium.com/machine-learning-vs-traditional-software-development-96923dc5ffbc), Bill Richmond.

**Referencia de esta sesión:** Designing Machine Learning Systems, Capítulo 1: Overview of Machine Learning Systems (Chip Huyen).

## Antes de empezar

Lectura:

**Según el artículo, ¿en qué se diferencia construir un sistema de machine learning de construir software tradicional?**

En el software tradicional una persona escribe las reglas y el programa las sigue: con la misma entrada da siempre la misma salida, y si algo está mal se corrige la línea. En machine learning las reglas salen de los datos: se escribe el código que aprende, y el comportamiento depende de con qué ejemplos se entrenó. Por eso se versionan datos y modelo además del código, la salida es una probabilidad que se evalúa con métricas, no con un sí o no, y el sistema puede empeorar sin que nadie cambie una línea.

**¿Qué fase necesita un proyecto de machine learning que no existiría si el mismo sistema se construyera con reglas escritas a mano?**

Conseguir y preparar datos etiquetados para aprender, y su consecuencia: entrenar y evaluar un modelo. Con reglas escritas a mano no hay nada que entrenar. También cambia el monitoreo: una regla fija no pierde exactitud porque cambie el comportamiento de los usuarios de la misma forma en que la pierde un modelo, así que hay que vigilar los datos y volver a entrenar.

## Las siete fases del ciclo de vida

Anota, en una frase, qué implica cada fase mientras se explica:

1. Formular el problema: decidir qué se predice, para quién, qué acción cambia y con qué métrica se sabrá si funcionó.
2. Conseguir y preparar los datos: ubicar las fuentes, traerlas, revisar su calidad y conseguir la etiqueta que el modelo va a aprender.
3. Construir features: convertir los datos en columnas que ayuden a predecir y que existan en el momento de la predicción.
4. Desarrollar y evaluar el modelo: comparar una línea base con modelos candidatos sobre datos que no vieron, con la métrica del negocio.
5. Desplegar: poner el modelo donde alguien lo usa, por lotes o como servicio, con el mismo cálculo de features que en el entrenamiento.
6. Monitorear: vigilar el sistema, los datos y los aciertos después del despliegue, con umbrales que digan cuándo actuar.
7. Comunicar: explicar resultados, límites y riesgos a quien decide, en sus términos.

**¿Qué significa que el ciclo sea iterativo? Da un ejemplo de una fase que regresa a otra.**

Que no se recorre una sola vez en línea recta: lo que se aprende en una fase obliga a volver a otra. Por ejemplo, en el monitoreo se ve que el recall cae porque cambió el comportamiento de los clientes, y se regresa a los datos (traer meses nuevos) y al modelo (reentrenar). O al construir features se descubre que la etiqueta está mal definida, y se vuelve a la formulación.

## Ejercicio 1: un filtro de spam

Enunciado: un servicio de correo quiere construir un filtro de spam.

**Respuesta 1, antes de ver la solución:** ¿qué datos necesita este proyecto, y de dónde sale la etiqueta "spam" o "no spam" de cada correo?

El contenido de los correos (asunto, cuerpo, enlaces), sus metadatos (remitente, dominio, hora, servidor de origen) y el historial del remitente. La etiqueta sale de los propios usuarios: marcan "es spam" o rescatan un correo de la carpeta de spam. Es barata pero ruidosa: muchos borran el spam sin marcarlo, y otros marcan como spam un boletín al que se suscribieron. Se puede completar con una muestra revisada a mano.

**Respuesta 2:** de las siete fases, ¿cuál crees que es la más fácil de subestimar en este proyecto? ¿Por qué?

El monitoreo. Quien manda spam cambia sus mensajes para esquivar el filtro, así que un modelo que hoy funciona empeora aunque nadie lo toque. Además, el error caro (un correo legítimo escondido en spam) casi no se reporta: el usuario no sabe que lo perdió.

**Las siete fases, tal como las resuelvo yo:**

1. Problema: clasificar cada correo al llegar; perder un correo legítimo cuesta más que dejar pasar un spam, así que la precisión pesa más que el recall.
2. Datos: correos históricos con la marca del usuario, sin duplicados de campañas masivas repartidos entre entrenamiento y prueba.
3. Features: palabras y enlaces del mensaje, reputación del dominio, si el remitente está en los contactos; nada que se sepa después de la entrega.
4. Modelo: línea base con reglas o Naive Bayes, y un clasificador mejor, evaluados con correos posteriores a los de entrenamiento.
5. Despliegue: en línea, en milisegundos, antes de mostrar el correo, con una carpeta de spam que se puede revisar.
6. Monitoreo: tasa de spam reportado, correos rescatados de la carpeta y cambios en los datos; reentrenamiento frecuente.
7. Comunicación: decirle al usuario por qué un correo fue a spam y cómo corregirlo, y al equipo, cuántos legítimos se pierden.

## Ejercicio 2: Zillow Offers

Enunciado: Zillow, la plataforma inmobiliaria más grande de Estados Unidos, operó Zillow Offers, un negocio en el que un algoritmo compraba casas directamente a sus dueños, a un precio calculado por el propio modelo, para revenderlas después con margen. El 2 de noviembre de 2021, Zillow anunció el cierre total del negocio: una pérdida de 304 millones de dólares en un solo trimestre, 9,680 casas compradas en ese trimestre que ya no podía revender al precio esperado, y el despido de 2,000 empleados.

**Respuesta 1, antes de ver la solución:** el modelo funcionó lo suficientemente bien como para escalar el negocio a miles de compras antes de fallar. ¿Qué te dice eso sobre si la falla estuvo en la fase de desarrollo del modelo?

Que la falla probablemente no estuvo solo ahí. Un modelo malo desde el inicio habría perdido dinero en las primeras compras, no después de miles. El modelo servía para el mercado con el que se entrenó; el problema fue seguir comprando al mismo ritmo cuando el mercado cambió, y eso pertenece al monitoreo y a cómo se definió el negocio.

**Respuesta 2:** ¿en qué fase ubicas el origen de la falla? Nombra el hecho del caso que sostiene tu respuesta.

En el monitoreo, con raíz en la formulación. El hecho: en un solo trimestre Zillow compró 9,680 casas que ya no podía revender al precio esperado, y perdió 304 millones. Esa cantidad solo se acumula si las compras siguen aunque el precio real de reventa ya se esté alejando del estimado. Cada casa vendida por debajo de lo previsto era un aviso, y ninguna regla frenó las compras. Es mi lectura: el enunciado no dice qué alertas tenía Zillow.

**El recorrido completo, tal como lo resuelvo yo:**

1. Problema: calcular un precio de compra que deje margen al revender; la pregunta difícil era el precio de dentro de varios meses, no el de hoy.
2. Datos: historial de ventas y características de las casas, que describen el mercado pasado.
3. Features: ubicación, tamaño, comparables; el enunciado no las detalla.
4. Modelo: lo bastante bueno para escalar a miles de compras.
5. Despliegue: el precio del algoritmo se convertía en una oferta real, con dinero de la empresa.
6. Monitoreo: origen de la falla. El error se supo al revender, con meses de retraso, y mientras tanto se siguió comprando.
7. Comunicación: el 2 de noviembre de 2021, con el cierre del negocio, 304 millones de pérdida y 2,000 despidos: tarde.

## Durante el ConcepTest

**Tu voto** (A, B, C o D):

Sin letra: las opciones se proyectaron en clase y no están en este README. En palabras: una falla se ubica en la fase donde se originó, señalando el hecho que la sostiene, aunque se haya detectado en otra.

**Tu razonamiento:**

La fase donde se ve el daño casi nunca es la fase donde nació. En Zillow el daño se vio en las cuentas del trimestre, pero se originó en no vigilar la diferencia entre el precio estimado y el de reventa. Corregir solo donde se ve (entrenar un modelo "más preciso") deja el problema igual.

**Después de discutir en pareja, ¿cambiaste de voto? ¿Por qué?**

No tengo anotada una discusión en pareja. Cambiaría de posición si apareciera un hecho que muestre que el modelo ya fallaba con datos del mismo período en que se entrenó: ahí el origen sería el desarrollo.

## Ejercicio 3: mapear un caso al ciclo de vida

En pareja. Cada pareja recibe uno de estos tres casos:

- [Caso A: la herramienta de reclutamiento de Amazon](./casos/caso-a-amazon-reclutamiento.md)
- [Caso B: Google Flu Trends](./casos/caso-b-google-flu-trends.md)
- [Caso C: el modelo de sepsis de Epic](./casos/caso-c-epic-sepsis.md)

Copia [`mapa-ciclo-de-vida.md`](./mapa-ciclo-de-vida.md) en esta misma carpeta con el nombre `mapa-<tu-nombre>.md` y llénalo con tu pareja a partir de los hechos del caso. Cada uno sube su propio archivo a su fork.

El criterio es el mismo de la diapositiva 12: ubicar un evento en una fase exige señalar el hecho del caso que lo sostiene (una fecha, una cifra, una decisión documentada). Si no hay un hecho que lo sostenga, escríbelo como hipótesis, no como mapeo.

Mi mapa: [`mapa-santiago.md`](./mapa-santiago.md), sobre el Caso C (el modelo de sepsis de Epic).

## Antes de la próxima sesión

Pregunta: si la falla de Zillow estuvo en cómo se vigiló el problema de negocio y no en el modelo en sí, ¿qué tendría que haber estado definido desde el principio del proyecto para detectar el problema antes de que costara 304 millones de dólares?

Un límite de error atado a la decisión de comprar: comparar, cada semana y por ciudad, el precio de reventa real contra el estimado, y una regla escrita de antemano (por ejemplo, si la diferencia promedio supera el margen dos semanas seguidas, se detienen las compras en esa ciudad). También un tope de casas en inventario, para que el peor caso tenga un costo conocido, y una persona con autoridad para frenar. Sin eso, el primer aviso fue la pérdida.
