# Mapa del ciclo de vida

**Caso:** C, el modelo de sepsis de Epic
**Estudiante:** Santiago Rodríguez
**Pareja:** sin pareja anotada

Para cada fase, anota qué hizo el equipo del caso y el hecho que lo sostiene. Si el caso no dice nada sobre una fase, escribe "el caso no lo documenta": eso también es información.

## Fase 1: Formular el problema

Qué hizo el equipo en esta fase:

Definió un puntaje de riesgo de sepsis para cada paciente hospitalizado, calculado de forma periódica, que genera una alerta al superar un umbral. La acción esperada es tratar antes.

Hecho del caso que lo sostiene (fecha, cifra o decisión):

"Cada hora de retraso en el tratamiento empeora el pronóstico"; el modelo "genera una alerta cuando ese puntaje supera un umbral".

## Fase 2: Conseguir y preparar los datos

Qué hizo el equipo en esta fase:

El caso no documenta con qué datos se entrenó. Solo dice que los hospitales no lo saben.

Hecho del caso que lo sostiene:

Los hospitales lo reciben "sin acceso completo a cómo se construyó".

## Fase 3: Construir features

Qué hizo el equipo en esta fase:

El caso no lo documenta. Que las variables dependan de cómo registra cada hospital sería una hipótesis mía, no un hecho del caso.

Hecho del caso que lo sostiene:

Ninguno: el modelo es propietario.

## Fase 4: Desarrollar y evaluar el modelo

Qué hizo el equipo en esta fase:

Epic y un sistema hospitalario cliente midieron el desempeño y lo reportaron. El resultado no se sostuvo en otro hospital.

Hecho del caso que lo sostiene:

AUC reportado entre 0.76 y 0.83 (Epic y University of Colorado Health), contra 0.63 en la validación externa de Michigan Medicine.

## Fase 5: Desplegar

Qué hizo el equipo en esta fase:

Lo distribuyó dentro de su sistema de historia clínica, con el mismo modelo para hospitales distintos.

Hecho del caso que lo sostiene:

"Fue implementado en cientos de hospitales de Estados Unidos".

## Fase 6: Monitorear

Qué hizo el equipo en esta fase:

El caso no documenta que Epic vigilara el desempeño en cada hospital. La medición la hicieron investigadores externos, de forma retrospectiva.

Hecho del caso que lo sostiene:

Michigan Medicine evaluó 38,455 hospitalizaciones entre diciembre de 2018 y octubre de 2019, cuando el modelo ya se usaba en cientos de hospitales.

## Fase 7: Comunicar

Qué hizo el equipo en esta fase:

Epic comunicó un AUC alto sin la información necesaria para verificarlo. La comunicación completa de los límites llegó desde afuera.

Hecho del caso que lo sostiene:

El 21 de junio de 2021 se publica el estudio en JAMA Internal Medicine, junto con un editorial que cuestiona usar modelos propietarios sin validación independiente.

## Diagnóstico

**¿En qué fase se originó la falla?**

En la Fase 4, desarrollar y evaluar el modelo: se dio por bueno un desempeño que no se había comprobado en hospitales distintos a los que lo reportaron.

**¿Qué hecho del caso lo demuestra?**

La distancia entre el AUC reportado (0.76 a 0.83) y el de la validación externa (0.63). En la práctica: no detectó al 67% de los pacientes con sepsis y aun así generó alertas para el 18% de todos los hospitalizados.

**¿En qué fase se detectó la falla?** Puede ser una fase distinta a la del origen.

En la Fase 6, monitorear, y la hizo un tercero: la evaluación retrospectiva de Michigan Medicine, publicada en 2021.

**¿Qué otra fase contribuyó a que la falla creciera o tardara en notarse?**

El despliegue. Se instaló en cientos de hospitales sin una prueba local previa, y como era propietario, cada hospital tenía pocas formas de notar el problema por su cuenta. La comunicación también ayudó: un AUC alto sin explicar con qué pacientes se midió da una confianza que no corresponde.

**Si el equipo hubiera regresado a tiempo a una fase anterior, ¿a cuál, y qué habría cambiado ahí?**

A la Fase 4, antes de desplegar en cada hospital. Habría corrido el modelo en silencio, sin mostrar alertas, sobre pacientes de ese hospital, para medir la sensibilidad y cuántas alertas genera. Con una sensibilidad de 33%, habría que ajustar el umbral, reentrenar con datos locales o no encenderlo.
