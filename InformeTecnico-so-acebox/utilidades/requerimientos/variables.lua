local configuracion = require("utilidades.requerimientos.configuracion")
local dispositivos = require("utilidades.requerimientos.dispositivos")
local sistema = require("utilidades.requerimientos.sistema")
local memorias = require("utilidades.requerimientos.memorias")
local marcas = require("utilidades.requerimientos.marcas")
local tecnologias = require("utilidades.requerimientos.tecnologias")
local carpeta = require("utilidades.requerimientos.carpeta").analizar_carpeta()

local variables = {

    caratula = configuracion.caratula,

    fecha = configuracion.fecha,

    descripcion = {
        sotano = {
            ubicacion = "Sótano",

            marca = marcas.sara.nombre,

            modelo = marcas.sara.modelo,

            serie = configuracion.descripcion.sotano.serie,

            tecnologia = tecnologias.fba
        }
    },

    disponibilidad = {
        enlace = configuracion.disponibilidad.enlace,

        sotano = {
            station = configuracion.disponibilidad.sotano.station,
            code = configuracion.disponibilidad.sotano.code,
            location = configuracion.disponibilidad.sotano.location,

            inicio = configuracion.disponibilidad.sotano.inicio,

            tamanio = carpeta.tamanio,
            archivos = carpeta.archivos,
            carpetas = carpeta.carpetas
        }
    },

    suministro = {
        sotano = {
            fuente = {
                marca = marcas.mean.nombre,
                modelo = marcas.mean.modelo,
                capacidad = marcas.mean.capacidad,
                vin = configuracion.suministro.sotano.fuente.vin,
                vout = configuracion.suministro.sotano.fuente.vout
            },
            controlador = {
                marca = marcas.morning.nombre,
                modelo = marcas.morning.modelo,
                capacidad = marcas.morning.capacidad,
                vin = configuracion.suministro.sotano.controlador.vin,
                vbat = configuracion.suministro.sotano.controlador.vbat,
                vcar = configuracion.suministro.sotano.controlador.vcar
            },
            bateria = {
                marca = marcas.ritar.nombre,
                modelo = marcas.ritar.modelo,
                arreglo = "paralelo",
                nro_bat = 2,
                capa_tota = "12V / 24Ah",
                vini = configuracion.suministro.sotano.bateria.vini,
                tini = configuracion.suministro.sotano.bateria.tini,
                vfin = configuracion.suministro.sotano.bateria.vfin,
                tfin = configuracion.suministro.sotano.bateria.tfin
            }
        }
    },

    dispositivos = {
        sotano = {
            interna = {
                memoria = memorias.emmc,
                libre = dispositivos.interna.libre,
                total = dispositivos.interna.total,
                porcentaje_libre = dispositivos.interna.porcentaje_libre
            },
            externa = {
                memoria = memorias.usb,
                libre = dispositivos.externa.libre,
                total = dispositivos.externa.total,
                porcentaje_libre = dispositivos.externa.porcentaje_libre
            }
        }
    },

    sistema = {
        sotano = {
            latitud = sistema.latitud,
            longitud = sistema.longitud,
            altitud = sistema.altitud,
            satelites = sistema.satelites
        }
    }
}

return variables