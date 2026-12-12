# Semana 3, Sesión 1: Contenedores para pipelines de proyectos

> Objetivo de la sesión: empaquetar el entorno de trabajo de tu proyecto propio en una imagen de Docker reproducible, y explicar qué problema de "funciona en mi máquina" resuelve un contenedor.

**Lectura previa de esta sesión:** ["How Docker Can Help You Become a More Effective Data Scientist"](https://medium.com/data-science/how-docker-can-help-you-become-a-more-effective-data-scientist-7fc048ef91d5), Towards Data Science / Medium.

**Referencia de esta sesión:** [Data Engineering Zoomcamp, Módulo 1 (DataTalksClub)](https://github.com/DataTalksClub/data-engineering-zoomcamp/tree/main/01-docker-terraform).

## Requisitos antes de esta sesión

Abre el Codespace de tu fork (ver [Tu ambiente de desarrollo](../../README.md#tu-ambiente-de-desarrollo) en el README del repositorio): Docker ya viene instalado. Confirma que funciona corriendo `docker run hello-world` en la terminal. Si prefieres trabajar en tu laptop, instala [Docker Desktop](https://www.docker.com/products/docker-desktop/) (Windows, Mac o Linux) y corre la misma verificación. Si tu proyecto necesita GPU o un ambiente que no corre bien en ninguna de las dos opciones, avísame antes de esta sesión.

El Codespace también es un contenedor, pero no reemplaza el Dockerfile que construyes hoy. El Codespace trae las herramientas del curso, iguales para todos. La imagen de tu proyecto trae solo lo que tu proyecto necesita para correr en cualquier máquina, incluida una que nunca abrió este repositorio.

## Antes de empezar

A partir de la lectura previa:

**Según el artículo, ¿qué diferencia hay entre una imagen de Docker y un contenedor?**

La imagen es la plantilla: un paquete que no cambia, con el sistema, las librerías y el código. El contenedor es una ejecución de esa imagen, con su propio proceso y sus propios archivos. De una imagen se pueden levantar muchos contenedores, y lo que se escribe en uno no modifica la imagen.

**¿Qué captura Docker, además de las librerías de Python, que un `requirements.txt` por sí solo no captura?**

La versión de Python, el sistema operativo y sus librerías (por ejemplo, las que necesita el cliente de Postgres), las variables de ambiente, la estructura de carpetas y el comando que se ejecuta. Un `requirements.txt` solo lista paquetes de Python.

## Pregunta de apertura

¿Por qué un notebook que corre perfecto en mi laptop podría fallar por completo en la tuya, aunque ambos tengan el mismo código?

Porque el resultado no depende solo del código. Puedo tener otra versión de Python o de pandas, una librería del sistema que tú no tienes, un archivo en una ruta que solo existe en mi máquina, o celdas corridas en un orden que no quedó escrito.

## Ejercicio 1: la imagen de un script con pandas y datos

Carpeta: [`starter/ejercicio1/`](./starter/ejercicio1/). `procesar.py` lee `datos/ventas.csv` con pandas, imprime el total por producto y guarda `datos/resumen_ventas.csv`. El [`Dockerfile`](./starter/ejercicio1/Dockerfile) ya construye, pero tiene dos `TODO`. Constrúyelo y córrelo antes de tocar nada:

```
cd laboratorios/semana-03-sesion-01/starter/ejercicio1
docker build -t procesar-ventas .
docker run procesar-ventas
```

**Respuesta 1, antes de ver la solución:** el Dockerfile fija `python:3.11-slim` y no solo `python`. ¿Qué cambiaría en un año si dijera solo `python`?

La imagen base: `python` sin versión apunta siempre a la más reciente. En un año traería otra versión de Python, y `pandas==2.2.2` podría no tener un paquete compilado para ella o no instalarse. El mismo Dockerfile construiría algo distinto sin que nadie lo cambie. `slim` además evita cientos de MB que no uso.

**Respuesta 2 (TODO 1):** si cambias una línea de `procesar.py` y vuelves a construir, ¿qué pasos se repiten? ¿Cómo reordenarías las líneas para que `pip install` no se repita?

Con `COPY . .` antes del `pip install`, se repiten los dos: al cambiar `procesar.py` cambia esa capa, y Docker vuelve a hacer todo lo que viene después. Lo medí: el `pip install` tardó 21.8 s otra vez. Hay que copiar primero `requirements.txt`, instalar, y copiar el código al final. Así, el mismo cambio dejó el `pip install` en `CACHED` y la construcción tardó menos de un segundo.

**Respuesta 3 (TODO 2):** `docker run procesar-ventas` termina sin imprimir nada y sin error. ¿Qué le falta a la imagen?

El comando por defecto. Sin `CMD`, el contenedor usa el de la imagen base, que es `python3`: abre el intérprete, no tiene una terminal conectada y termina con código 0. Falta `CMD ["python", "procesar.py"]`.

**Respuesta 4 (TODO 3, el comando de `docker run`):** con los TODO 1 y 2 resueltos, la imagen solo copia `procesar.py`. ¿Encuentra `datos/ventas.csv` al correr? Y si lo encontrara, ¿dónde quedaría `resumen_ventas.csv` cuando el contenedor termina?

No lo encuentra: termina con `FileNotFoundError: [Errno 2] No such file or directory: 'datos/ventas.csv'`, porque los datos no están en la imagen. Y si los copiara adentro, `resumen_ventas.csv` quedaría dentro del contenedor y se perdería al borrarlo. Con `-v` la carpeta `datos/` de mi máquina se ve en `/app/datos`, y el archivo queda en mi máquina.

**Lo que confirmó la salida, TODO por TODO:**

Dockerfile final:

```dockerfile
FROM python:3.11-slim
WORKDIR /app
COPY requirements.txt .
RUN pip install -r requirements.txt
COPY procesar.py .
CMD ["python", "procesar.py"]
```

- TODO 1: después de cambiar `procesar.py`, `[4/5] RUN pip install` sale `CACHED` y solo se repite `COPY procesar.py`.
- TODO 2: `docker run` ya imprime algo; sin volumen, el `FileNotFoundError`.
- TODO 3: `docker run --rm -v "$(pwd)/datos:/app/datos" procesar-ventas` da monitor 409.99, teclado 117.50 y mouse 33.50, y deja `datos/resumen_ventas.csv` en mi carpeta.

Lo que no esperaba: sin `CMD` no hay ningún error. El contenedor termina con código 0 sin haber hecho nada, que es peor que fallar.

## Durante el ConcepTest

**Tu voto, antes de discutir en pareja** (A, B, C o D):

Sin letra: las opciones se proyectaron en clase y no están en este README. En palabras: la imagen fija el ambiente, el contenedor es desechable, y los datos entran y salen por un volumen.

**Tu razonamiento:**

Lo comprobé con el Ejercicio 1. El mismo código dio el mismo resultado dentro y fuera del contenedor porque la imagen fija Python 3.11 y pandas 2.2.2, y el archivo de salida solo sobrevivió cuando la carpeta estaba montada.

**Después de discutir en pareja, ¿cambiaste de voto? ¿Por qué?**

No tengo anotada una discusión en pareja. Cambiaría de posición si el archivo escrito sin volumen apareciera en mi carpeta al terminar el contenedor, y no aparece.

## Ejercicio 2: la imagen de un resumen de clientes

Solo o en pareja. Carpeta: [`starter/ejercicio2/`](./starter/ejercicio2/). `resumir_clientes.py` cuenta los clientes por ciudad y guarda `datos/clientes_por_ciudad.csv`; `contar_filas.py` guarda el total de clientes en `datos/conteo.txt`. Escribe el `Dockerfile` con el mismo patrón del Ejercicio 1 (TODO 1 a 3), y después:

- **TODO 4:** corre la imagen con un volumen para que `clientes_por_ciudad.csv` aparezca en tu carpeta `datos/`.
- **TODO 5:** corre `contar_filas.py` con la misma imagen, sin cambiar el Dockerfile ni volver a construir. Pista: lo que escribes después del nombre de la imagen en `docker run` reemplaza el `CMD`.

Revisa tu avance con:

```
bash comprobar.sh
```

**Respuesta 1:** ¿qué comando usaste en el TODO 5? ¿Qué significa, entonces, que `CMD` sea el comando "por defecto"?

`docker run --rm -v "$(pwd)/datos:/app/datos" resumir-clientes python contar_filas.py`. Respondió `8 clientes. Guardado en datos/conteo.txt`. `CMD` es lo que corre si no digo nada; lo que escribo después del nombre de la imagen lo reemplaza, solo en esa ejecución.

**Respuesta 2:** si borras `datos/clientes_por_ciudad.csv` de tu carpeta y corres la imagen otra vez sin `-v`, ¿qué pasa?

Falla antes de escribir nada: `FileNotFoundError: ... 'datos/clientes.csv'`, porque la imagen no tiene los datos. `clientes_por_ciudad.csv` no reaparece en mi carpeta. Al correr otra vez con `-v`, sí.

**Si terminas antes:** `contar_filas.py` no usa pandas. ¿Valdría la pena una imagen aparte para él, sin `pip install`? ¿Qué ganarías y qué perderías?

Para este caso, no. Ganaría tamaño (la base pesa 215 MB y la imagen con pandas 524 MB) y una construcción más rápida. Perdería simplicidad: dos Dockerfile que mantener y dos imágenes que actualizar, para un script de diez líneas que ya corre en la que existe. Valdría la pena si `contar_filas.py` se usara solo, en muchas máquinas o muy seguido.

## Ejercicio 3: el Dockerfile de tu propio proyecto

Usa el mismo patrón de los Ejercicios 1 y 2, aplicado al ambiente de tu proyecto. Parte de la plantilla [`plantilla-dockerfile/Dockerfile`](./plantilla-dockerfile/Dockerfile), que trae los `TODO` marcados en vez del Dockerfile en blanco. Tu proyecto vive en [`psets/proyecto/`](../../psets/README.md) durante todo el semestre: copia la plantilla a la raíz de `psets/proyecto/` y trabaja ahí, con tu script de ingesta en `psets/proyecto/ingesta/`.

### Paso 1: identifica tus dependencias reales (5 minutos)

Lista las librerías externas que tu proyecto necesita (lo que normalmente instalarías con `pip install`). Si todavía no tienes un `requirements.txt`, créalo ahora con esa lista, en `psets/proyecto/`, al lado del Dockerfile. Fija la versión de cada librería (`pandas==2.2.2`, no solo `pandas`), como el `requirements.txt` de la raíz del repositorio: sin versión, la imagen que construyas en un mes puede traer una librería distinta de la que probaste hoy.

Lo que necesita la ingesta, en [`semana-07-sesion-01/proyecto/requirements.txt`](../semana-07-sesion-01/proyecto/requirements.txt):

```
pandas==2.2.2
sqlalchemy==2.0.30
psycopg2-binary==2.9.9
```

scikit-learn, dbt y Spark no van aquí: los usan otras etapas, y el servicio de predicción tiene su propia lista.

### Paso 2: completa el Dockerfile (10 minutos)

Edita `psets/proyecto/Dockerfile`: resuelve cada `TODO`, decidiendo el orden de las instrucciones pensando en la cache (dependencias antes que código), y agrega un volumen en tus notas si tu proyecto lee o escribe datos.

### Paso 3: construye y verifica (5 minutos)

```
docker build -t <nombre-de-tu-proyecto> .
docker run <con -v si tu proyecto usa datos> <nombre-de-tu-proyecto>
```

Confirma que el resultado dentro del contenedor coincide con correr tu código directamente en tu máquina.

Construí [`semana-07-sesion-01/proyecto/Dockerfile`](../semana-07-sesion-01/proyecto/Dockerfile) con `docker build -t ecu911-ingesta:1.0 .` y corrí la ingesta de seis meses de muestra dentro del contenedor y directamente con Python 3.11 en mi máquina, cada una contra una base vacía. Las dos cargaron 1840 filas, y los CSV exportados son idénticos (mismo MD5, `303a03e5…`). El volumen que hace falta es el de la fuente, en solo lectura; el resultado queda en Postgres. La única diferencia es la dirección de la base: `postgres:5432` dentro de la red de Docker y `localhost:5433` desde mi máquina, y por eso va en variables de ambiente.

## Antes de la próxima sesión

Ya tienes tu proyecto empaquetado en una imagen reproducible.

Pregunta: ¿qué pasa si necesitas provisionar el almacenamiento de datos donde ese contenedor va a leer y escribir, sin hacerlo a mano cada vez?

Que cada persona lo arma distinto y nadie sabe exactamente qué creó: otra versión de la base, otro puerto, una clave olvidada. La solución es describir la base, la red y el volumen en un archivo que se versiona junto al código y se levanta con un comando. Eso es infraestructura como código, con Docker Compose o Terraform.
