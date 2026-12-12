-- Cada dia comparado con el promedio de su propio canton: asi Quito y
-- Nangaritza se pueden leer en la misma escala. Los dias sin registro no
-- entran.
with promedios as (
    select
        cod_canton,
        avg(n_emergencias) as promedio_canton
    from {{ ref('stg_emergencias') }}
    where not es_sin_registro
    group by cod_canton
)

select
    e.id_canton_dia,
    c.canton,
    c.provincia,
    e.fecha,
    e.dia_semana,
    e.n_emergencias,
    e.n_emergencias / p.promedio_canton as demanda_relativa
from {{ ref('stg_emergencias') }} as e
join {{ ref('stg_cantones') }} as c on e.cod_canton = c.cod_canton
join promedios as p on e.cod_canton = p.cod_canton
where not e.es_sin_registro
