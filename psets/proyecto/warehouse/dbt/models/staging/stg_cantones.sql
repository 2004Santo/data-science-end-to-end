-- Una fila por canton: los nombres se guardan una vez, no en cada dia.
select distinct
    cod_canton,
    canton,
    cod_provincia,
    provincia
from raw_emergencias
