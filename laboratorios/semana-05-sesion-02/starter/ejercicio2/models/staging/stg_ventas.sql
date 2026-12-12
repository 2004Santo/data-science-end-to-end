-- TODO 1: lista las columnas de raw_ventas que el resto del proyecto usa.
-- TODO 5: cuando la prueba unique de id_venta falle, corrige aqui la
-- causa, sin tocar raw_ventas ni ventas.csv.
-- La venta 4 llego dos veces con todas sus columnas iguales: es la misma
-- venta, asi que distinct deja una sola fila.
select distinct
    id_venta,
    id_producto,
    fecha,
    unidades
from raw_ventas
