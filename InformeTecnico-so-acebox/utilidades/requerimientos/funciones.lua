local funciones = {}

-- Obtener día del año (DOY)
function funciones.dia_del_anio(fecha)

    local los_dias = {31, 28, 31, 30, 31, 30, 31, 31, 30, 31, 30, 31}

    local anio = fecha.anio
    local mes = fecha.mes
    local dia = fecha.dia

    -- Comprobar año bisiesto
    if (anio % 4 == 0 and anio % 100 ~= 0) or (anio % 400 == 0) then
        los_dias[2] = 29
    end

    local obtiene = dia

    for i = 1, mes - 1 do
        obtiene = obtiene + los_dias[i]
    end

    return string.format("%d%03d", anio, obtiene)
end


-- Calcular días transcurridos
function funciones.calcular_dias(variables)

    local fecha1 = variables.disponibilidad.sotano.inicio
    local fecha2 = variables.fecha

    local t1 = os.time({
        day = fecha1.dia,
        month = fecha1.mes,
        year = fecha1.anio,
        hour = 0,
        min = 0,
        sec = 0
    })

    local t2 = os.time({
        day = fecha2.dia,
        month = fecha2.mes,
        year = fecha2.anio,
        hour = 0,
        min = 0,
        sec = 0
    })

    return math.floor(os.difftime(t2, t1) / 86400)
end

-- Calcular tiempo de descarga
function funciones.tiempo_descarga(hora1, hora2)

    local h1, m1 = hora1:match("(%d+):(%d+)")
    local h2, m2 = hora2:match("(%d+):(%d+)")

    local t1 = tonumber(h1) * 60 + tonumber(m1)
    local t2 = tonumber(h2) * 60 + tonumber(m2)

    return t2 - t1
end

return funciones