local configuracion = {

    caratula = {
        edificio = "Almada",
        nro = 99
    },

    fecha = {
        dia = 21,
        mes = 11,
        anio = 2026
    },

    descripcion = {
        sotano = {
            serie = nil
        }
    },

    disponibilidad = {
        enlace = "https://mega.io/es",

        sotano = {
            station = "ED",
            code = "SI59N",
            location = "00",

            inicio = {
                dia = 12,
                mes = 9,
                anio = 2024
            }
        }
    },

    suministro = {
        sotano = {
            fuente = {
                vin = 229.4,
                vout = 14.2
            },
            controlador = {
                vin = 14.1,
                vbat = 13.8,
                vcar = 13.9
            },
            bateria = {
                vini = 13.2,
                tini = "13:34",
                vfin = 12.7,
                tfin = "14:12"
            }
        }
    },

    dispositivos = {
        sotano = {
            interna = {
                libre = 15526.67
            }
        }
    }
}

return configuracion