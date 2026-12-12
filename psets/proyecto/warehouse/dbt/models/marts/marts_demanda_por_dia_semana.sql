-- Que dia de la semana se concentra la demanda en cada canton? Es lo que usa
-- el responsable operativo para armar turnos sin modelo.
select
    canton,
    dia_semana,
    count(*) as dias,
    sum(n_emergencias) as emergencias,
    avg(n_emergencias) as promedio_diario,
    avg(demanda_relativa) as demanda_relativa
from {{ ref('int_demanda_relativa') }}
group by canton, dia_semana
order by canton, dia_semana
