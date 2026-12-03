local f = {}

f.variables = require("utilidades.requerimientos.variables")

local funciones = require("utilidades.requerimientos.funciones")

-- Fecha del documento
f.variables.fecha.doy = funciones.dia_del_anio(f.variables.fecha)

-- Fecha de inicio del registro del sótano
f.variables.disponibilidad.sotano.inicio.doy = funciones.dia_del_anio(f.variables.disponibilidad.sotano.inicio)

-- Días transcurridos
f.variables.disponibilidad.sotano.dias = funciones.calcular_dias(f.variables)

-- Tiempo de descarga
f.variables.suministro.sotano.bateria.tiempo_descarga = funciones.tiempo_descarga(f.variables.suministro.sotano.bateria.tini, f.variables.suministro.sotano.bateria.tfin)

return f