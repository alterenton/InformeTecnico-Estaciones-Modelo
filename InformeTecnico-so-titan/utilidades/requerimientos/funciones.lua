local funciones = {}

local lfs = require("lfs")

-- La entrada para esta funcion es:
-- carpeta = [[C:\Users\Hyerson\Documents\Informes_Mantenimientos\RPMNTTO-2026-068__Conecta\EdificioTorreConecta679\Sotano\Datos]]

function funciones.carpeta(directorio)

    local resultado = {
        tamanio = 0,
        archivos = 0,
        carpetas = 0
    }

    local function formatear(bytes)
        if bytes >= 1024^3 then
            return string.format("%.2f GB", bytes/1024^3)
        else
            return string.format("%.2f MB", bytes/1024^2)
        end
    end

    -- Funcion interna recursiva
    local function analizar(ruta)

        for archivo in lfs.dir(ruta) do

            if archivo ~= "." and archivo ~= ".." then

                local completa = ruta .. "/" .. archivo
                local atributos = lfs.attributes(completa)

                if atributos then

                    if atributos.mode == "directory" then

                        resultado.carpetas = resultado.carpetas + 1

                        -- Analizar el contenido de la subcarpeta
                        analizar(completa)

                    elseif atributos.mode == "file" then

                        resultado.archivos = resultado.archivos + 1
                        resultado.tamanio = resultado.tamanio + atributos.size

                    end
                end
            end
        end
    end

    -- Validar directorio inicial
    local atributos = lfs.attributes(directorio)

    if not atributos or atributos.mode ~= "directory" then
        return nil, "Directorio inexistente o no valido"
    end

    analizar(directorio)

    return {
        tamanio = formatear(resultado.tamanio),
        archivos = resultado.archivos,
        carpetas = resultado.carpetas
    }
end


return funciones