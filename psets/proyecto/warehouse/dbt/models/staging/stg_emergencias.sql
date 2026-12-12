-- Una fila por canton y dia: los hechos. Es el unico modelo, con stg_cantones,
-- que lee la tabla cruda.
select
    id_canton_dia,
    cod_canton,
    fecha,
    dia_semana,
    n_emergencias,
    es_sin_registro,
    es_periodo_anomalo
from raw_emergencias
