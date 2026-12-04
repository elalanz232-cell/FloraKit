"""
FloraKit - Descargador de dataset desde iNaturalist
-----------------------------------------------------
Este script recorre la lista de 30 especies, busca observaciones
en iNaturalist (Argentina, con foto, licencia libre) y descarga
las imagenes a base_datos/nombre_especie/

Requisitos (instalar antes de correr):
    pip install requests

Como correrlo:
    python3 descargar_dataset.py
"""

import os
import time
import requests

# ---------------------------------------------------------------
# 1. Configuracion general
# ---------------------------------------------------------------

CARPETA_BASE = "base_datos"          # donde se van a guardar las fotos
FOTOS_POR_ESPECIE = 20                # cuantas fotos intentamos bajar por especie
PAIS_ARGENTINA_PLACE_ID = 6793        # id de "Argentina" dentro de iNaturalist

URL_OBSERVACIONES = "https://api.inaturalist.org/v1/observations"

# ---------------------------------------------------------------
# 2. Nuestra lista de especies
#    Cada una tiene un nombre principal y un nombre alternativo
#    (por si el primero no aparece en iNaturalist).
#    Si no hay alternativo, dejamos el mismo nombre repetido.
# ---------------------------------------------------------------

ESPECIES = [
    {"comun": "Ceibo",                 "principal": "Erythrina crista-galli",       "alternativo": "Erythrina crista-galli"},
    {"comun": "Algarrobo blanco",      "principal": "Neltuma alba",                 "alternativo": "Prosopis alba"},
    {"comun": "Algarrobo negro",       "principal": "Neltuma nigra",                "alternativo": "Prosopis nigra"},
    {"comun": "Espinillo",             "principal": "Vachellia caven",              "alternativo": "Acacia caven"},
    {"comun": "Chañar",                "principal": "Geoffroea decorticans",        "alternativo": "Geoffroea decorticans"},
    {"comun": "Mistol",                "principal": "Ziziphus mistol",              "alternativo": "Ziziphus mistol"},
    {"comun": "Tala",                  "principal": "Celtis tala",                  "alternativo": "Celtis tala"},
    {"comun": "Ombú",                  "principal": "Phytolacca dioica",            "alternativo": "Phytolacca dioica"},
    {"comun": "Anacahuita",            "principal": "Blepharocalyx salicifolius",   "alternativo": "Blepharocalyx salicifolius"},
    {"comun": "Timbo / Pacará",        "principal": "Enterolobium contortisiliquum","alternativo": "Enterolobium contortisiliquum"},
    {"comun": "Lapacho rosado",        "principal": "Handroanthus impetiginosus",   "alternativo": "Tabebuia impetiginosa"},
    {"comun": "Palo borracho",         "principal": "Ceiba speciosa",               "alternativo": "Chorisia speciosa"},
    {"comun": "Jacarandá",             "principal": "Jacaranda mimosifolia",        "alternativo": "Jacaranda mimosifolia"},
    {"comun": "Guayaba / Feijoa",      "principal": "Acca sellowiana",              "alternativo": "Feijoa sellowiana"},
    {"comun": "Arrayán",               "principal": "Luma apiculata",               "alternativo": "Myrceugenia apiculata"},
    {"comun": "Pehuén",                "principal": "Araucaria araucana",           "alternativo": "Araucaria araucana"},
    {"comun": "Calafate",              "principal": "Berberis microphylla",         "alternativo": "Berberis buxifolia"},
    {"comun": "Amancay",               "principal": "Alstroemeria aurea",           "alternativo": "Alstroemeria aurantiaca"},
    {"comun": "Chilco",                "principal": "Fuchsia magellanica",          "alternativo": "Fuchsia magellanica"},
    {"comun": "Marcela",               "principal": "Achyrocline satureioides",     "alternativo": "Achyrocline satureioides"},
    {"comun": "Carqueja",              "principal": "Baccharis trimera",            "alternativo": "Baccharis trimera"},
    {"comun": "Paico",                 "principal": "Dysphania ambrosioides",       "alternativo": "Chenopodium ambrosioides"},
    {"comun": "Poleo",                 "principal": "Mentha pulegium",              "alternativo": "Mentha pulegium"},
    {"comun": "Matico",                "principal": "Buddleja globosa",             "alternativo": "Buddleja globosa"},
    {"comun": "Salvia guaranítica",    "principal": "Salvia guaranitica",           "alternativo": "Salvia guaranitica"},
    {"comun": "Achira",                "principal": "Canna indica",                 "alternativo": "Canna indica"},
    {"comun": "Yerba de la víbora",    "principal": "Asclepias mellodora",          "alternativo": "Asclepias mellodora"},
    {"comun": "Margarita punzó",       "principal": "Glandularia peruviana",        "alternativo": "Verbena peruviana"},
    {"comun": "Azucenita de bañado",   "principal": "Zephyranthes candida",         "alternativo": "Zephyranthes candida"},
    {"comun": "Aguapé / Camalote",     "principal": "Pontederia cordata",           "alternativo": "Pontederia cordata"},
]


# ---------------------------------------------------------------
# 3. Funciones
# ---------------------------------------------------------------

def buscar_observaciones_por_nombre(nombre_cientifico, cantidad):
    """
    Busca observaciones reales (con foto) de esa especie en Argentina,
    usando el NOMBRE directamente (no un ID de taxon).

    Por que asi: descubrimos que el ID que devuelve el buscador de
    taxones (/v1/taxa) a veces no coincide con el ID que usan las
    observaciones reales (por ejemplo cuando una especie cambio de
    nombre cientifico con el tiempo). Buscando por taxon_name
    evitamos ese problema por completo.

    Pedimos calidad "research" + "needs_id" (dejamos afuera las
    "casual", que son las mas flojas: sin fecha/ubicacion confiable,
    o plantas en maceta fuera de su habitat). Esto filtra un poco
    la basura sin dejarnos casi sin resultados.
    """
    parametros = {
        "taxon_name": nombre_cientifico,
        "place_id": PAIS_ARGENTINA_PLACE_ID,
        "quality_grade": "research,needs_id",
        "photos": "true",
        "per_page": cantidad,
        "order_by": "votes",
    }
    try:
        respuesta = requests.get(URL_OBSERVACIONES, params=parametros, timeout=15)
    except requests.exceptions.RequestException as error:
        print(f"      (fallo de conexion buscando observaciones: {error})")
        return []

    if respuesta.status_code != 200:
        return []

    datos = respuesta.json()
    return datos.get("results", [])


def buscar_observaciones_sin_filtro_calidad(nombre_cientifico, cantidad):
    """
    Ultimo recurso: busca sin exigir ningun nivel de calidad.
    Se usa solo si la busqueda filtrada no encontro nada,
    para no perder la especie por completo.
    """
    parametros = {
        "taxon_name": nombre_cientifico,
        "place_id": PAIS_ARGENTINA_PLACE_ID,
        "photos": "true",
        "per_page": cantidad,
        "order_by": "votes",
    }
    try:
        respuesta = requests.get(URL_OBSERVACIONES, params=parametros, timeout=15)
    except requests.exceptions.RequestException as error:
        print(f"      (fallo de conexion buscando observaciones: {error})")
        return []

    if respuesta.status_code != 200:
        return []

    datos = respuesta.json()
    return datos.get("results", [])


def buscar_observaciones_con_alternativa(especie, cantidad):
    """
    Intenta en este orden, parando en el primero que de resultados:
      1. Nombre principal, con filtro de calidad (research+needs_id)
      2. Nombre alternativo, con filtro de calidad
      3. Nombre principal, SIN filtro de calidad (ultimo recurso)
      4. Nombre alternativo, SIN filtro de calidad (ultimo recurso)
    Devuelve (lista_de_observaciones, nombre_usado, con_filtro_calidad).
    """
    resultados = buscar_observaciones_por_nombre(especie["principal"], cantidad)
    if len(resultados) > 0:
        return resultados, especie["principal"], True

    if especie["alternativo"] != especie["principal"]:
        resultados = buscar_observaciones_por_nombre(especie["alternativo"], cantidad)
        if len(resultados) > 0:
            return resultados, especie["alternativo"], True

    print(f"   (sin resultados con filtro de calidad, aflojando el filtro...)")

    resultados = buscar_observaciones_sin_filtro_calidad(especie["principal"], cantidad)
    if len(resultados) > 0:
        return resultados, especie["principal"], False

    if especie["alternativo"] != especie["principal"]:
        resultados = buscar_observaciones_sin_filtro_calidad(especie["alternativo"], cantidad)
        if len(resultados) > 0:
            return resultados, especie["alternativo"], False

    return [], None, False


def descargar_foto(url_foto, ruta_destino):
    """
    Descarga una imagen desde una URL y la guarda en el disco.
    """
    try:
        respuesta = requests.get(url_foto, timeout=15)
    except requests.exceptions.RequestException as error:
        print(f"      (fallo descargando foto: {error})")
        return False

    if respuesta.status_code == 200:
        with open(ruta_destino, "wb") as archivo:
            archivo.write(respuesta.content)
        return True
    return False


def nombre_carpeta_seguro(nombre_comun):
    """
    Convierte "Timbo / Pacará" en "timbo_pacara", sin espacios,
    barras ni tildes, para que sirva como nombre de carpeta.
    """
    reemplazos = {
        "á": "a", "é": "e", "í": "i", "ó": "o", "ú": "u", "ñ": "n",
        "/": "", " - ": "_",
    }
    texto = nombre_comun.lower()
    for original, nuevo in reemplazos.items():
        texto = texto.replace(original, nuevo)
    texto = texto.replace(" ", "_")
    texto = texto.replace("__", "_")
    return texto.strip("_")


# ---------------------------------------------------------------
# 4. Programa principal
# ---------------------------------------------------------------

def main():
    if not os.path.exists(CARPETA_BASE):
        os.makedirs(CARPETA_BASE)

    resumen = []  # para el reporte final

    for especie in ESPECIES:
        print(f"\nBuscando: {especie['comun']} ({especie['principal']})")

        observaciones, nombre_usado, con_filtro = buscar_observaciones_con_alternativa(especie, FOTOS_POR_ESPECIE)

        if len(observaciones) == 0:
            print(f"   Sin observaciones con foto en Argentina (con ningun nombre).")
            resumen.append((especie["comun"], 0, "sin fotos"))
            continue

        calidad_texto = "con filtro calidad" if con_filtro else "SIN filtro calidad"
        print(f"   Encontrada como '{nombre_usado}' -> {len(observaciones)} observaciones ({calidad_texto})")

        carpeta_especie = os.path.join(CARPETA_BASE, nombre_carpeta_seguro(especie["comun"]))
        if not os.path.exists(carpeta_especie):
            os.makedirs(carpeta_especie)

        contador_descargadas = 0

        for indice, observacion in enumerate(observaciones):
            fotos = observacion.get("photos", [])
            if len(fotos) == 0:
                continue

            # Pedimos la version "medium" de la foto (buen balance tamaño/calidad)
            url_foto = fotos[0]["url"].replace("square", "medium")

            nombre_archivo = f"{nombre_carpeta_seguro(especie['comun'])}_{indice+1}.jpg"
            ruta_destino = os.path.join(carpeta_especie, nombre_archivo)

            exito = descargar_foto(url_foto, ruta_destino)
            if exito:
                contador_descargadas += 1

            time.sleep(0.5)  # pausa breve para no saturar la API

        print(f"   Descargadas {contador_descargadas} fotos -> {carpeta_especie}")
        estado_final = "ok (con filtro)" if con_filtro else "ok (sin filtro)"
        resumen.append((especie["comun"], contador_descargadas, estado_final))

        time.sleep(1)  # pausa entre especie y especie

    # ---------------------------------------------------------------
    # 5. Reporte final
    # ---------------------------------------------------------------
    print("\n" + "=" * 50)
    print("RESUMEN FINAL")
    print("=" * 50)
    for nombre_comun, cantidad, estado in resumen:
        print(f"  {nombre_comun:25s} -> {cantidad:2d} fotos  ({estado})")


if __name__ == "__main__":
    main()