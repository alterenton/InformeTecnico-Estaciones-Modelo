local configuracion = require("utilidades.requerimientos.configuracion")

local marcas = require("utilidades.requerimientos.marcas")
local tecnologias = require("utilidades.requerimientos.tecnologias")

local funciones = require("utilidades.requerimientos.funciones")

local variables = {
    caratula = configuracion.caratula,
    fecha = configuracion.fecha,
    descripcion = {
        sotano = {
            ubicacion = "Sótano",
            marca = marcas.nano.nombre,
            modelo = marcas.nano.modelo,
            tecnologia = tecnologias.fba,
            serie = configuracion.descripcion.sotano.serie
        }
    },
    disponibilidad = {
        enlace = configuracion.disponibilidad.enlace,
        sotano = {
            station = configuracion.disponibilidad.sotano.station,
            code = configuracion.disponibilidad.sotano.code,
            location = configuracion.disponibilidad.sotano.location,
            inicio = configuracion.disponibilidad.sotano.inicio,
            tamanio = funciones.carpeta(configuracion.disponibilidad.sotano.carpeta).tamanio,
            archivos = funciones.carpeta(configuracion.disponibilidad.sotano.carpeta).archivos,
            carpetas = funciones.carpeta(configuracion.disponibilidad.sotano.carpeta).carpetas
        }
    }
}

return variables