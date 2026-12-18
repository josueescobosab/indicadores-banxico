with series as (

    select * from {{ ref('stg_banxico__series') }}

),

promedio_mensual as (

    select
        indicador,
        date_trunc('month', fecha)::date as mes,
        avg(valor) as valor_promedio,
        count(*) as observaciones

    from series
    group by indicador, mes

),

ancho as (

    select
        mes,
        avg(valor_promedio) filter (where indicador = 'tipo_cambio_fix') as tipo_cambio_fix,
        avg(valor_promedio) filter (where indicador = 'tiie_28') as tiie_28,
        avg(valor_promedio) filter (where indicador = 'tasa_objetivo') as tasa_objetivo,
        avg(valor_promedio) filter (where indicador = 'inpc') as inpc

    from promedio_mensual
    group by mes

)

select * from ancho
