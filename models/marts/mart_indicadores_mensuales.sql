with mensual as (

    select * from {{ ref('int_indicadores_mensuales') }}

),

calculos as (

    select
        mes,
        round(tipo_cambio_fix, 4) as tipo_cambio_fix,
        round(tiie_28, 4) as tiie_28,
        round(tasa_objetivo, 4) as tasa_objetivo,
        inpc,
        round(100 * (inpc / lag(inpc, 12) over (order by mes) - 1), 2) as inflacion_anual,
        round(100 * (tipo_cambio_fix / lag(tipo_cambio_fix) over (order by mes) - 1), 2) as variacion_mensual_tipo_cambio,
        round(avg(tipo_cambio_fix) over (
            order by mes
            rows between 2 preceding and current row
        ), 4) as tipo_cambio_promedio_movil_3m

    from mensual

),

final as (

    select
        *,
        round(tasa_objetivo - inflacion_anual, 2) as tasa_real_ex_post

    from calculos

)

select * from final
