with fuente as (

    select * from {{ source('banxico', 'banxico_series') }}

),

renombrado as (

    select
        id_serie || '_' || fecha as id_registro,
        id_serie,
        indicador,
        strptime(fecha, '%d/%m/%Y')::date as fecha,
        dato::double as valor

    from fuente

)

select * from renombrado
