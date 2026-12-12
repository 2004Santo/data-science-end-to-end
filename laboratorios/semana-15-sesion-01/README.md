# Semana 15, Sesión 1: Ética operativa y criterios de retirada de modelos

> Objetivo de la sesión: argumentar bajo qué criterios operativos y éticos el modelo de tu proyecto, u otro caso real discutido en clase, debería ajustarse o retirarse de producción.

**Lectura previa de esta sesión:** ["AI Model Lifecycle Management: From Development to Decommissioning"](https://blog.cognitiveview.com/ai-model-lifecycle-management-from-development-to-decommissioning/), CognitiveView.

**Referencia de esta sesión:** *Designing Machine Learning Systems*, Cap. 11: The Human Side of Machine Learning.

## Requisitos antes de esta sesión

Nada nuevo que instalar. Los dos ejercicios usan los datos de noviembre de la Semana 13: los viajes con la tarifa estimada y la cobrada, y los pagos con sus contracargos.

## Antes de empezar

A partir de la lectura previa:

**¿En qué fases divide el artículo la vida de un modelo? ¿Qué dice sobre cuándo hay que retirarlo y qué hay que hacer al retirarlo?**

En fases encadenadas: diseño y desarrollo (definir el problema, preparar los datos, entrenar), validación y pruebas, despliegue, monitoreo y mantenimiento en producción (desempeño, deriva, sesgo, reentrenamiento), y retiro (decommissioning), todo bajo gobernanza y documentación. Sobre el retiro dice que un modelo se retira cuando queda obsoleto, su desempeño ya no alcanza, lo reemplaza uno mejor o deja de cumplir una norma o política; y que retirarlo es un proceso planificado: avisar a quienes dependen de él, pasar a la alternativa (otro modelo o el proceso manual) sin cortar el servicio, archivar el modelo, sus datos y su documentación para auditoría, revocar accesos y apagar la infraestructura, y documentar por qué se retiró.

**El artículo dice que un modelo se retira cuando queda obsoleto o deja de cumplir una norma. ¿Alcanza eso para decidir, un lunes cualquiera, si el modelo de tu proyecto se apaga?**

No. "Obsoleto" o "deja de cumplir una norma" no dicen qué número mirar, con qué umbral, durante cuánto tiempo, ni quién decide. Un lunes cualquiera hace falta una regla que se pueda calcular con el monitoreo: en mi proyecto, apagar si el costo de las alertas (FN = 10, FP = 1) es mayor o igual que no tener modelo en el promedio de tres meses ya publicados, con quién decide y quién se entera definidos de antemano. Sin eso, la decisión depende de quién mire y cuándo.

## Pregunta de apertura

La sesión pasada te pregunté bajo qué condición apagarías el modelo de tu proyecto, y quién tendría que enterarse. Escribe tu respuesta de entonces, o la de hoy si cambió.

Lo apagaría si, en el promedio de los últimos tres meses ya publicados (la verdad llega ~30 días después de cada mes), las alertas cuestan lo mismo o más que no tenerlas: costo por 100 cantón-días con el modelo ≥ sin modelo, con FN = 10 y FP = 1. En ese punto solo agregan refuerzos de turno sin anticipar picos. Lo decide la coordinación operativa del ECU 911 con la propuesta del equipo de datos; se enteran los responsables de cada cantón que reciben las alertas (desde qué fecha dejan de llegar y que vuelven a planificar como antes) y quien financia el proyecto.

## Ejercicio 1: el criterio de la tarifa, en código

Carpeta: [`starter/ejercicio1/`](./starter/ejercicio1/). [`tarifas_noviembre.csv`](./starter/ejercicio1/tarifas_noviembre.csv) son los mismos 1156 viajes de la sesión pasada. [`criterio_retirada.py`](./starter/ejercicio1/criterio_retirada.py) aplica, semana por semana, un criterio escrito en las constantes del principio: cuándo se reentrena el modelo, cuándo se apaga y qué zonas hay que revisar. Los 4 `TODO`: el ajuste, el retiro, las zonas y la decisión.

```
python criterio_retirada.py
```

**Respuesta 1 (TODO 1 y 2):** el 47% de los pasajeros pagó más de 20% sobre lo estimado en la semana del 16 de noviembre. ¿Apagarías el modelo esa misma semana, o esperarías a la siguiente? ¿Qué pierdes en cada caso?

Esperaría a la siguiente, como dice la regla (dos semanas seguidas sobre 25%). Esa misma semana lo marcaría `ajustar`: reentrenar con las tarifas nuevas. Si lo apago esa semana, pierdo un modelo que con una semana más de datos se puede corregir, y me arriesgo a apagarlo por una semana rara (un feriado, una tormenta); los pasajeros quedan sin estimación. Si espero, pierdo una semana más de pasajeros cobrados por encima de lo que vieron (la del 23: 46.4%, unos 1000 dólares de más y sus reclamos). Con un daño tan claro y un cambio de tarifa conocido, esa segunda semana la usaría para tener listo el reemplazo, no para seguir mirando.

**Respuesta 2 (TODO 3):** antes del aumento del 16 de noviembre, el modelo parecía funcionar: solo 4.4% de los pasajeros pagaba más de 20% sobre lo estimado. ¿Crees que eso vale igual para todas las zonas de origen? ¿Cuál esperas que esté peor, y por qué?

No: un 4.4% del total puede esconder una zona mucho peor. Esperaba que estuviera peor una zona con viajes de taxímetro largos o con mucho tráfico variable (más incertidumbre en la duración), o una zona con pocos viajes en el entrenamiento, donde el modelo aprendió menos. Salió Harlem: 10.3% de sus 39 viajes antes del 16 pagó más de 20% sobre lo estimado, más del doble del 4.4% total. Los viajes desde el aeropuerto, con tarifa fija, casi no tienen error.

**Respuesta 3 (TODO 4):** la tabla final dice `ajustar` en la semana del 16 y `retirar` en la del 23. ¿Qué tiene que pasar el día que el script dice `retirar`? ¿Qué ve el pasajero en la app a partir de ese momento?

Ese día se ejecuta el retiro planificado: el equipo avisa al responsable del producto, que aprueba apagarlo; el servicio deja de usar el modelo (se quita el alias `produccion` o se activa la alternativa), y queda registrado por qué y desde cuándo. Se mantiene archivado para auditoría y para comparar con el reemplazo. El pasajero, desde ese momento, deja de ver la tarifa estimada del modelo: ve un rango o una estimación simple por distancia y tarifa oficial (la del taxímetro), con un aviso de que el precio final es el del taxímetro, hasta que el modelo reentrenado pase su validación y vuelva a producción.

## Durante el ConcepTest

**Tu voto, antes de discutir en pareja** (A, B, C o D):

Sin letra: las opciones se proyectaron en clase y no están en este README. En palabras: el criterio de retirada se escribe antes de necesitarlo, con una métrica, un umbral, un plazo y un responsable; y se mira también por grupos.

**Tu razonamiento:**

Con la regla escrita, el script dijo `ajustar` en la semana del 16 de noviembre y `retirar` en la del 23, sin discutirlo en plena crisis. El promedio también esconde cosas: antes del aumento, 4.4% de los pasajeros pagaba de más en total, pero en Harlem era el 10.3%.

**Después de discutir en pareja, ¿cambiaste de voto? ¿Por qué?**

No tengo anotada una discusión en pareja. Cambiaría de posición si el daño fuera grave o irreversible, como en un modelo médico: ahí no esperaría dos semanas, lo apagaría con la primera señal.

## Ejercicio 2: el criterio del fraude

Solo o en pareja. Carpeta: [`starter/ejercicio2/`](./starter/ejercicio2/). Los pagos de noviembre de la Semana 13, con un archivo nuevo, [`tarjetas.csv`](./starter/ejercicio2/tarjetas.csv), que dice si cada tarjeta es nacional o extranjera. Hoy es 14 de diciembre. [`criterio_fraude.py`](./starter/ejercicio2/criterio_fraude.py) tiene los mismos pasos del Ejercicio 1, con el recall en vez del MAE, el costo semanal de la Semana 14 en vez de los pasajeros que pagan de más, y el origen de la tarjeta en vez de la zona. Los pasos 1 a 3 tienen `TODO`. Los pasos 4 (la decisión) y 5 (nuevo: las semanas que todavía no se pueden juzgar) solo tienen un comentario. Resuelve y corre `python comprobar.py` hasta que los cinco pasos digan `OK`; después, `python criterio_fraude.py`.

**Respuesta 1:** ¿qué decisión te dio la semana del 23 de noviembre? ¿Por qué el script no la juzga todavía, si su recall ya está calculado?

`esperar`. Su recall (0.394) está calculado, pero la semana no es madura: termina el domingo 29 de noviembre y un fraude puede confirmarse hasta 21 días después, el 20 de diciembre. Al 14 de diciembre faltan contracargos por llegar, que hoy cuentan como pagos legítimos; el recall y el costo de esa semana todavía pueden cambiar, y decidir `retirar` con ellos sería apagar el modelo con un número incompleto.

**Respuesta 2:** ¿qué origen de tarjeta te salió para revisar? Ponlo en la unidad de quien paga: de cada 100 compras legítimas de ese grupo, ¿a cuántas el sistema las manda a revisión? ¿Y en el total?

Tarjetas extranjeras. Antes del 16 de noviembre, de cada 100 compras legítimas con tarjeta extranjera, el sistema mandó unas 10 a revisión (9.8 de 100, en 244 pagos legítimos), contra 3.5 de cada 100 en el total (y 2.9 en las tarjetas nacionales): casi tres veces más. Cada una es un cliente legítimo al que se le retiene o revisa el pago.

**Respuesta 3:** ese grupo aparece en las semanas en que el modelo funcionaba bien: el recall era 0.77 y 0.74. ¿Ajustar, retirar o seguir igual? ¿Quién tendría que decidirlo, y qué necesita saber?

Ajustar, no retirar: el modelo funciona para el total (recall 0.77 y 0.74), pero castiga a un grupo. Opciones: reentrenar con más compras extranjeras legítimas, revisar si alguna feature es un sustituto del origen, o usar un umbral distinto para ese grupo; y vigilar su tasa de falsas alarmas cada semana. No es solo una decisión técnica: la tendría que tomar el responsable del producto o del negocio (con cumplimiento o legal, si tratar distinto a extranjeros puede ser un problema), con el equipo de datos. Necesita saber: cuántos clientes extranjeros afecta y cuánto cuesta cada revisión innecesaria (clientes perdidos, quejas), cuántos fraudes reales vienen de ese grupo (si su fraude también es mayor, parte de las alarmas se justifica), y cuánto subirían los fraudes no detectados si se baja la revisión para ellos.

**Si terminas antes:** cambia `HOY` a `"2026-12-21"` y corre de nuevo. ¿Qué cambia en la semana del 23, y por qué una semana de espera cambió la decisión?

Con `HOY = "2026-12-21"` la semana del 23 queda madura (21 días después del 29 de noviembre es el 20 de diciembre) y pasa de `esperar` a `retirar`: llegaron más contracargos, su recall sube a 0.402 y su costo a 2056 dólares, más del doble de una semana normal (867); con la del 16 (2359), son dos semanas seguidas con daño. La semana de espera no cambió el modelo: cambió lo que se sabía de él. Hasta que llegan todos los fraudes, la decisión no se puede tomar con seguridad.

## Ejercicio 3: el criterio de retirada de tu proyecto

Usa tu proyecto en [`psets/proyecto/`](../../psets/README.md). Esta vez no hay plantilla.

### Entregable: `docs/criterio_retirada.md`

- **Qué reemplaza al modelo** si se apaga: la línea base de tu PSet 3, una regla o el proceso de antes, y qué pierde quien usa las predicciones mientras tanto.
- **Las condiciones**, cada una con su respuesta (revisar, ajustar o retirar), una métrica que tu monitoreo ya registra (la de desempeño, la de deriva o una de sistema), el umbral, cuántos períodos seguidos tiene que cumplirse y por qué ese número.
- **Al menos una condición por grupo:** el grupo de tus datos donde un error del modelo cae sobre alguien distinto (una zona, un tipo de cliente, un producto), con su métrica desagregada y el mínimo de casos para juzgarlo. Si en tu proyecto ninguno aplica, explica por qué.
- **Qué riesgo justifica cada condición:** operativo (lo que cuesta un error) o ético (a quién perjudica y si puede reclamar).
- **Quién decide y quién se entera** en cada respuesta, y qué tiene que cumplir una versión nueva para volver a producción.
- **Lo que tu criterio no ve:** una situación en que el modelo empeora sin que ninguna condición se cumpla.

**¿Qué condición de tu criterio se hubiera cumplido ya, con los datos de tu monitoreo de las Semanas 13 y 14?**

Con la simulación de producción (`psets/proyecto/monitoreo/desempeno_mensual.csv`, julio de 2025 a agosto de 2026): las condiciones de `ajustar` (3 y 4) ya se habrían cumplido en abril de 2026: el modelo costó más que no tenerlo dos meses seguidos (marzo: 51.94 contra 48.39; abril: 78.00 contra 76.67) y su recall fue 0.000 y 0.087, bajo 0.14. Con la verdad publicada ~30 días después, el aviso habría llegado a fines de mayo. La de retirar (5: promedio de tres meses con costo ≥ sin modelo) queda justo en el límite en agosto de 2026 (junio a agosto: 50.18 contra 50.18): por el criterio se apaga, salvo que la versión ajustada ya esté en producción. La condición por cantón (6) también se cumple: Nangaritza, Tulcán, Montalvo y Quito tienen recall < 0.14 con al menos 10 picos. Las de sistema y deriva (1 y 2) no se cumplieron: 0 errores de servidor y PSI máximo 0.171. Detalle en [`psets/proyecto/docs/criterio_retirada.md`](../../psets/proyecto/docs/criterio_retirada.md).

**¿En qué grupo de tus datos el error del modelo perjudica más, y por qué ese y no otro?**

En los cantones pequeños y rurales: Nangaritza (recall 0.052), Tulcán (0.083) y Montalvo (0.136), contra 0.281 en total. Ahí un pico sin aviso perjudica más porque tienen menos personal y unidades: un día de demanda alta sin refuerzo deja emergencias sin atender a tiempo, mientras que una ciudad grande absorbe mejor un pico con lo que ya tiene. Además, sus conteos son chicos y ruidosos, así que el modelo aprende poco de ellos y el error se concentra justo donde la capacidad para compensarlo es menor. El criterio de retirada tiene una condición por cantón (la 6): recall < 0.14 con al menos 10 picos en un semestre lleva a revisarlo con el responsable del cantón y, si se repite, a ajustar el modelo o el umbral para ese cantón.

## Antes de la próxima sesión

**Sin lectura nueva.** La próxima sesión es el Laboratorio Integrador II: el recorrido de las Semanas 8 a 15 (warehouse en DuckDB, entrenamiento, registro, predicción por lotes, monitoreo y criterio de retirada) en un solo proyecto, sobre reservas de hotel. Llega con MLflow respondiendo en tu Codespace (`bash .devcontainer/mlflow-server.sh` desde la raíz si no responde). El PSet 4 vence ese día.
