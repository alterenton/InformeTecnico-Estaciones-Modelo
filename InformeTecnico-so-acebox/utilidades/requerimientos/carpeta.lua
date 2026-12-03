local lfs = require("lfs")

local carpeta = {}

local function formato_tamanio(bytes)
    if bytes >= 1024^3 then
        return string.format("%.2f GB", bytes / 1024^3)
    else
        return string.format("%.2f MB", bytes / 1024^2)
    end
end

function carpeta.analizar_carpeta()

    local resultado = {
        tamanio = 0,
        archivos = 0,
        carpetas = 0
    }

    -- Ubicacion del script
    local directorio_script = lfs.currentdir()

    -- Localizar carpeta Datos
    local ruta_datos =
        directorio_script .. "/../Sotano/Datos"

    -- Recorrido recursivo
    local function recorrer(directorio)

        for archivo in lfs.dir(directorio) do

            if archivo ~= "." and archivo ~= ".." then

                local ruta_completa = directorio .. "/" .. archivo
                local atributos = lfs.symlinkattributes(ruta_completa)

                if atributos then

                    if atributos.mode == "directory" then

                        resultado.carpetas = resultado.carpetas + 1
                        recorrer(ruta_completa)

                    elseif atributos.mode == "file" then

                        resultado.archivos = resultado.archivos + 1
                        resultado.tamanio =
                            resultado.tamanio + atributos.size

                    end
                end
            end
        end
    end

    -- Verificar existencia de Datos
    local atributos = lfs.attributes(ruta_datos)

    if not atributos or atributos.mode ~= "directory" then
        error("No se encontro la carpeta Datos: " .. ruta_datos)
    end

    recorrer(ruta_datos)

    return {
        tamanio = formato_tamanio(resultado.tamanio),
        archivos = resultado.archivos,
        carpetas = resultado.carpetas
    }

end

return carpeta
