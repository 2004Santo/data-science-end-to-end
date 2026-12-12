# Semana 7, Sesión 2: Repaso Medio Semestre

> Objetivo de la sesión: consolidar los conceptos de formulación de problemas e infraestructura de datos mediante preguntas dirigidas por ustedes mismos, y relacionar el concepto de contrato de datos con el pipeline de su propio proyecto.

**Lectura previa de esta sesión:** ["What Is a Data Contract?"](https://www.ibm.com/think/topics/data-contract), IBM Think.

**Referencia:** ["From Monolith to Contract-Driven Data Mesh"](https://towardsdatascience.com/from-monolith-to-contract-driven-data-mesh/), Towards Data Science.

Esta sesión no tiene un ejercicio de código nuevo. Es una guía de repaso: la llenas antes de la sesión, con tus propias preguntas sin resolver, y la usas durante la sesión para seguir el turno de preguntas y la discusión del cierre.

## Antes de la sesión: tu pregunta por categoría

Para cada categoría, escribe la pregunta concreta que todavía no puedes responder con seguridad, no una duda general. "No entendí bien Kestra" no se puede resolver en dos minutos; "no sé por qué mi flow no espera a que Postgres esté listo" sí.

Si una categoría ya te quedó completamente clara, escribe "sin pregunta" y seguimos a la siguiente en clase.

**Formulación de problemas (Semanas 1-2):**

¿Cómo defiendo un umbral de decisión cuando nadie me puede decir cuánto cuesta cada error? En mi proyecto usé que un pico no anticipado cuesta 10 veces una falsa alarma, pero ese 10 es un supuesto mío.

**Contenedores e infraestructura como código (Semana 3):**

Si reconstruyo una imagen con el mismo tag, ¿cómo sé después cuál de las dos versiones produjo un dato que ya está en la base?

**Orquestación y calidad de datos (Semana 4):**

Si un mes se publica corregido dos meses después, ¿cómo se entera mi flow de que tiene que volver a cargarlo, si el trigger solo mira el mes anterior?

**Warehouse y modelado analítico (Semana 5):**

¿Cuándo conviene que un modelo intermedio de dbt sea una tabla y no una vista, si los dos dan el mismo resultado?

**Procesamiento batch y streaming (Semana 6):**

¿A partir de qué tamaño compensa Spark frente a DuckDB en una sola máquina? Con mi muestra, DuckDB responde al instante y Spark tarda más en arrancar que en calcular.

**Integración de principio a fin (Semana 7, Sesión 1):**

¿Quién debería correr `limpiar.py`, la carga y dbt después de la ingesta? Hoy Kestra orquesta solo la ingesta, y los pasos siguientes los corro en orden a mano.

## Durante el turno de preguntas

Espacio para anotar, de las preguntas de tus compañeros, la que más te sirvió a ti también (la que resolvió algo que no habías anotado como tu propia pregunta):

No tengo anotadas las preguntas de mis compañeros. De las mías, la que más me sirvió responder fue la de la imagen con el mismo tag: lo probé en el integrador y Kestra usó la versión nueva sin avisar. Desde entonces, un cambio que altera el resultado lleva un tag nuevo.

## Discusión complementaria, contrato de datos

**Antes de la discusión, a partir de la lectura:** según el artículo de IBM, ¿qué distingue a un contrato de datos de la documentación tradicional de un esquema?

Que es un acuerdo entre quien produce y quien consume, y que está escrito en código, así que se puede hacer cumplir de forma automática. Además del esquema cubre reglas de calidad, significado de los campos, niveles de servicio (cuándo llega el dato) y quién es el responsable. La documentación tradicional describe; si el productor cambia algo, nada la obliga a ser cierta.

**Pregunta de la discusión:** ¿qué garantiza un contrato de datos entre el equipo que produce y el equipo que consume un pipeline, que una prueba de dbt corriendo en silencio no garantiza por sí sola?

Que el productor sabe que alguien depende de ese dato y se compromete a no cambiarlo sin avisar. La prueba de dbt corre del lado del consumidor, cuando el dato malo ya llegó, y solo revisa lo que a alguien se le ocurrió probar. No detecta que `monto` pasó a incluir impuestos si sigue siendo un número sin nulos, ni le avisa a nadie si el fallo queda en un log. El contrato define el significado, el plazo y el responsable, y frena el cambio en el origen.

**Después de la discusión, ¿qué agregarías o cambiarías de tu respuesta?**

Agregaría el caso de mi proyecto, que encontré después: la semana en que Cuenca aparece con 0 emergencias pasa `unique` y `not_null` sin problema. Ninguna prueba sobre la forma del dato lo detecta. Un contrato que diga "un día sin registro se envía vacío, nunca como 0" sí lo habría evitado.

**Aplicado a tu propio proyecto:** de las pruebas `unique`/`not_null` que ya escribiste en el `schema.yml` de dbt (Semana 5, Sesión 2), elige una columna de tu warehouse cuyo significado exacto no queda claro solo con el nombre de la columna (¿una fecha en qué huso horario? ¿un monto con o sin impuesto?). Escribe, en una frase, la aclaración que le harías a alguien que fuera a consumir esa tabla sin haber visto tu código.

`n_emergencias`: es la cantidad de incidentes registrados por el ECU 911 en ese cantón entre las 00:00 y las 23:59, hora de Ecuador (UTC-5), de todos los servicios juntos; 0 significa que no hubo incidentes, y vacío, que el centro no registró ese día.

## Antes de la próxima sesión

La próxima sesión es la Evaluación Medio Semestre. Repasa las seis categorías del mapa de repaso de esta sesión, con especial atención a las preguntas que anotaste arriba.
