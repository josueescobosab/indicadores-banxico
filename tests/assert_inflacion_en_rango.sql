-- La inflación anual en México desde 2016 ha estado entre 0% y 15%.
-- Un valor fuera de ese rango indica un error de cálculo o de datos.

select mes, inflacion_anual
from {{ ref('mart_indicadores_mensuales') }}
where inflacion_anual is not null
  and (inflacion_anual < 0 or inflacion_anual > 15)
