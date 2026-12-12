# Semana 10, Sesión 1: Entrenamiento y comparación de modelos I: línea base y ensamblajes

> Objetivo de la sesión: entrenar un modelo de línea base y un modelo de ensamblaje sobre los datos preparados de tu proyecto, y aplicar regularización cuando el modelo se sobreajusta, sin derivar la matemática del descenso de gradiente.

**Lectura previa de esta sesión:** ["Ensembles in Machine Learning"](https://towardsdatascience.com/ensembles-in-machine-learning-9128215629d1/), Towards Data Science.

**Referencia de esta sesión:** [Ensemble methods (documentación oficial de scikit-learn)](https://scikit-learn.org/stable/modules/ensemble.html).

## Requisitos antes de esta sesión

Nada nuevo que instalar: todo lo de hoy está en scikit-learn, que ya usaste la sesión pasada. Ten a mano el script `pipeline_proyecto.py` de tu proyecto, de la Semana 9, Sesión 2.

Los laboratorios de hoy son notebooks: entrenar y comparar modelos es experimentar, y en un notebook vuelves a correr solo el modelo que cambiaste, sin reentrenar los demás. La preparación no se copia en el notebook: se importa del script, para que todos los modelos usen exactamente la misma.

## Antes de empezar

A partir de la lectura previa:

**Según el artículo, ¿qué es un ensamblaje, y en qué se diferencian bagging y boosting en la forma de combinar sus modelos?**

Un ensamblaje combina las predicciones de varios modelos para obtener una sola, mejor que la de cada uno. En bagging los modelos se entrenan en paralelo e independientes, cada uno sobre una muestra con reemplazo de los datos (y en el bosque aleatorio, con un subconjunto de columnas), y se promedian o votan. En boosting se entrenan en secuencia: cada modelo nuevo se concentra en los errores que dejaron los anteriores, y la predicción es la suma ponderada de todos.

**¿Por qué un promedio de muchos árboles puede equivocarse menos que el mejor de esos árboles por separado?**

Porque cada árbol se equivoca de forma distinta: tiene mucha varianza y sus errores dependen de la muestra con la que se entrenó. Si los errores no están muy correlacionados, al promediar se cancelan en parte y la varianza baja, mientras que el sesgo queda casi igual. El mejor árbol solo, en cambio, conserva todo su error propio.

## Pregunta de apertura

Ya tienes los datos listos para entrenar. Si entrenas dos modelos sobre el mismo conjunto y uno da un error mucho menor en entrenamiento que en prueba, ¿qué le está pasando?

Está sobreajustando: aprendió detalles y ruido de los datos de entrenamiento que no se repiten en datos nuevos. Su error de entrenamiento es optimista; el de prueba es el que dice cómo le irá en producción.

## Ejercicio 1: línea base, un árbol y un bosque

Notebook: [`starter/ejercicio1_linea_base_y_ensamblaje.ipynb`](./starter/ejercicio1_linea_base_y_ensamblaje.ipynb), sobre [`starter/viajes_features.csv`](./starter/viajes_features.csv), el mismo de la sesión pasada. La preparación de la Semana 9 está en [`starter/preparacion_taxis.py`](./starter/preparacion_taxis.py) y el notebook la importa. Ya trae una función `evaluar` que entrena cada modelo, mide el error absoluto medio en entrenamiento y en prueba, y lo registra en una tabla. Los 4 `TODO` son los modelos, cada uno en su celda. Córrelo completo una vez antes de tocar nada (**Run All**).

**Respuesta 1 (TODO 1):** la línea base predice siempre la mediana de la tarifa. ¿Cuánto esperas que se equivoque en promedio? ¿Para qué sirve un modelo que no usa ninguna columna?

Espero un error del orden de la dispersión de la tarifa alrededor de su mediana, unos 12-13 dólares, y así fue: 13.20 en entrenamiento y 12.53 en prueba. Sirve de piso: cualquier modelo que no la supere por mucho no está aprendiendo nada de las columnas, y la diferencia con la línea base dice cuánto valor aporta el modelo.

**Respuesta 2 (TODO 2):** un árbol sin límite puede seguir partiendo los datos hasta dejar un viaje por hoja. ¿Qué error esperas en entrenamiento, y qué esperas en prueba?

En entrenamiento, casi 0: con un viaje por hoja el árbol memoriza cada tarifa (salió 0.0029). En prueba, un error bastante mayor, porque esas hojas también memorizaron el ruido: salió 1.70, peor que el árbol limitado.

**Respuesta 3 (TODO 3 y 4):** ¿qué esperas que pase con la brecha entre entrenamiento y prueba al limitar la profundidad? ¿Y con 200 árboles promediados?

Al limitar la profundidad, el error de entrenamiento sube pero la brecha se achica y la prueba mejora (de 1.70 a 1.27, brecha 0.26). Con 200 árboles promediados espero que la prueba mejore frente al árbol sin límite, porque el promedio reduce la varianza, aunque en entrenamiento sigue muy bajo y la brecha no desaparece: el bosque dio 0.47 en entrenamiento y 1.30 en prueba (brecha 0.82), casi igual al árbol limitado.

**Lo que confirmó la tabla, TODO por TODO:**

| Modelo | Entrenamiento | Prueba | Brecha |
|---|---|---|---|
| linea base | 13.1998 | 12.5308 | −0.6690 |
| arbol sin limite | 0.0029 | 1.7017 | 1.6988 |
| arbol max_depth=8 | 1.0098 | 1.2728 | 0.2630 |
| bosque aleatorio | 0.4743 | 1.2989 | 0.8245 |

El árbol limitado y el bosque quedan casi empatados en prueba; el bosque tarda ~1 s contra 0.01 s.

## Durante el ConcepTest

**Tu voto, antes de discutir en pareja** (A, B, C o D):

Sin letra: las opciones se proyectaron en clase y no están en este README. En palabras: un modelo se elige por su error en datos que no vio y por su brecha, nunca por su error de entrenamiento.

**Tu razonamiento:**

El árbol sin límite tuvo 0.0029 de error en entrenamiento y 1.70 en prueba; limitado a profundidad 8, 1.01 y 1.27. El que parecía perfecto era el peor de los dos. Limitar o regularizar empeora un poco el entrenamiento a cambio de funcionar con viajes nuevos.

**Después de discutir en pareja, ¿cambiaste de voto? ¿Por qué?**

No tengo anotada una discusión en pareja. Cambiaría de posición si al limitar el árbol subieran los dos errores: eso sería subajuste, y habría que darle más flexibilidad.

## Ejercicio 2: regularizar una regresión que se sobreajusta

Solo o en pareja. Notebook: [`starter/ejercicio2_regularizacion.ipynb`](./starter/ejercicio2_regularizacion.ipynb), sobre el mismo `viajes_features.csv` y con la misma preparación importada. Mismo esqueleto del Ejercicio 1; `evaluar` acepta además `grado_interacciones=3`, que agrega como columnas todos los productos entre columnas hasta grado 3. Los pasos 1 a 3 tienen `TODO`; los pasos 4 y 5 solo tienen la comprobación. Complétalos hasta que todas digan `OK`.

**Respuesta 1:** ¿cuántas columnas recibe la regresión con interacciones de grado 3, y cuántas filas de entrenamiento hay? ¿Qué tiene que ver esa comparación con el error en prueba que obtuviste?

3275 columnas (todos los productos de las 25 columnas preparadas hasta grado 3) contra 2380 filas de entrenamiento: hay más coeficientes que filas. La regresión puede ajustar el entrenamiento casi a la perfección (0.93) sin aprender un patrón general, y en prueba explota: con las versiones del curso (scikit-learn 1.5.2) el error en prueba fue 3 465 408 422, una brecha enorme.

**Respuesta 2:** ¿qué cambió entre `lineal grado 3` y `ridge grado 3` en el error de entrenamiento, y qué cambió en el de prueba? ¿Por qué Ridge empeora un poco en entrenamiento?

En entrenamiento, Ridge empeora un poco (de 0.93 a 1.03); en prueba mejora muchísimo (de 3.5 mil millones a 1.32). Ridge castiga los coeficientes grandes, así que ya no puede usar las 3275 columnas para memorizar cada viaje: pierde un poco de ajuste en entrenamiento a cambio de generalizar.

**Respuesta 3:** ¿qué modelo quedó mejor en prueba? ¿Cuánto mejor que la línea base?

El gradient boosting, con 1.2754 en prueba, contra 12.5308 de la línea base: se equivoca unas 10 veces menos (11.26 dólares menos por viaje en promedio).

**Si terminas antes:** la brecha de la línea base es negativa (se equivoca menos en prueba que en entrenamiento). ¿Cómo puede pasar eso con un modelo que no aprende nada?

La línea base predice siempre la misma mediana del entrenamiento; su error solo depende de qué tan dispersas están las tarifas de cada conjunto alrededor de ese número. Por azar de la división, los 595 viajes de prueba tienen tarifas un poco menos dispersas (o más cerca de esa mediana) que los de entrenamiento, así que el mismo número constante se equivoca menos ahí.

## Ejercicio 3: los primeros modelos de tu proyecto

Usa tu pipeline de la Semana 9, Sesión 2, con la misma división de entrenamiento y prueba. Esta vez no hay plantilla: escribe el notebook tú.

### Entregable 1: `modelos_proyecto.ipynb`

Un notebook, en la misma carpeta que tu `pipeline_proyecto.py` (`psets/proyecto/modelado/`), que importe de ahí la preparación y la división (`from pipeline_proyecto import cargar_y_dividir, construir_preparacion`) en vez de copiarlas, y que entrene:

- Una línea base. Elige la que corresponde a tu problema y justifícala abajo: `DummyRegressor` o `DummyClassifier`, o una regla del dominio (por ejemplo, "mañana igual que hoy" si predices una serie en el tiempo).
- Un modelo lineal (`Ridge` si es regresión, `LogisticRegression` si es clasificación), con la regularización que haga falta.
- Un ensamblaje (`RandomForestRegressor`, `GradientBoostingRegressor` o sus versiones `Classifier`).

### Entregable 2: `resultados_proyecto.csv`

Una fila por modelo, con la métrica de tu proyecto en entrenamiento y en prueba, la brecha y los segundos de entrenamiento, escrita por el notebook. Antes de hacer commit, reinicia el kernel y corre todo: la tabla tiene que salir de una corrida completa, no de celdas corridas en momentos distintos.

### Entregable 3: respuestas

**¿Cuál es tu línea base, y por qué esa y no otra?**

`DummyClassifier(strategy="prior")`, que le da a cada día la probabilidad de alta demanda que hubo en entrenamiento (8,9%) sin mirar ninguna columna. Mi problema es una clasificación desbalanceada evaluada con precisión promedio (AP), y la AP de ese clasificador es justo la tasa de la clase 1 (0,064 en prueba): el piso que cualquier modelo útil tiene que superar. Una regla tipo "igual que hace 4 días" no se puede escribir directo, porque la etiqueta es relativa al P90 de cada cantón y día de la semana, que no es una columna de entrada. Notebook: [`psets/proyecto/modelado/modelos_proyecto.ipynb`](../../psets/proyecto/modelado/modelos_proyecto.ipynb), tabla en `resultados_proyecto.csv`.

**¿Alguno de tus modelos se sobreajusta? Muestra la evidencia con números de tu tabla.**

Sí. El bosque sin límite tiene AP 1,000 en entrenamiento y 0,125 en prueba: brecha de 0,875, memoriza cada día. El gradient boosting (0,372 → 0,141, brecha 0,23) y el bosque regularizado (0,414 → 0,140, brecha 0,27) también tienen brecha, pero mucho menor. La logística casi no sobreajusta (0,203 → 0,125, brecha 0,08).

**¿Qué regularización aplicaste (o por qué no hizo falta), y qué cambió en la tabla?**

En el bosque, `min_samples_leaf=20`: cada hoja necesita al menos 20 días. La AP de entrenamiento bajó de 1,000 a 0,414, la brecha de 0,875 a 0,274 y la AP de prueba subió de 0,125 a 0,140. En la logística probé `C` = 0,01, 1 y 100: con 0,01 (mucha regularización) se queda corta (0,084 en prueba), y entre 1 y 100 casi no cambia (0,125 y 0,122), así que la regularización por defecto alcanza.

**¿Cuánto mejora tu mejor modelo a la línea base?**

El mejor en prueba es el gradient boosting con AP 0,141, frente a 0,064 de la línea base: 2,2 veces (+0,077). Es una mejora real pero modesta; el bosque regularizado queda prácticamente empatado (0,140).

## Antes de la próxima sesión

**Lectura:** ["Machine Learning vs LLM: Differences, Applications & Impact"](https://www.neuralconcept.com/post/ml-vs-llm-key-differences-applications-engineering-impact), Neural Concept.

Para estimar la tarifa de un viaje, podrías entrenar un ensamblaje, entrenar una red neuronal o escribirle a un LLM los datos del viaje y pedirle un número. ¿Qué tendrías que medir de cada opción, además del error, para decidir cuál usar en la app de taxis?

Además del error, mediría: el costo de entrenar y de cada predicción (el LLM cobra por token en cada viaje; los modelos propios cuestan casi nada al predecir), la latencia (la app tiene que mostrar la tarifa en el momento), la consistencia (el LLM puede dar números distintos para el mismo viaje), la explicabilidad (poder decirle al pasajero o al conductor por qué cuesta eso), y la dependencia de un proveedor externo y de mandarle datos de los viajes.
