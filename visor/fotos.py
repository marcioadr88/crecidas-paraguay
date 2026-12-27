"""Las fotos de satélite que muestra el visor: una por crecida, la más cercana al pico que salió sin nubes.

De la crecida en curso va la más nueva con las tres ciudades sin nubes: el visor la muestra como "Última foto satelital", al lado del dato de hoy.
Cuando sale otra, se reemplaza su fecha acá.
"""

OBRAS = "Desde entonces hubo obras y rellenos en la costa."
VIEJA = "Es anterior a la Costanera y a los rellenos de la costa: hoy el agua no llegaría igual."
DMH_NIVELES = "https://www.meteorologia.gov.py/nivel-rio/indexconvencional.php"

# (fecha, sensor, crecida, nota, de dónde sale el pico que cita la nota: (quién, enlace) o None)
FOTOS = [
    ("2026-11-13", "s2", "Antes de la crecida", "El río estaba bajo: así se ve sin inundación.", None),
    ("2026-12-18", "s2", "Esta crecida", "El agua se ve gris claro: es el reflejo del sol.", None),
    ("2014-07-19", "oli", "Crecida de 2014", f"El pico fue de 7,38 m, nueve días antes. {OBRAS}",
     ("Última Hora", "https://www.ultimahora.com/el-rio-paraguay-baja-16-cm-su-pico-maximo-asuncion-n813848")),
    ("2019-06-06", "s2", "Crecida de 2019", f"El pico fue de 7,58 m, en mayo. {OBRAS}",
     ("DMH, boletín de junio de 2019", "https://www.meteorologia.gov.py/wp-content/uploads/2019/07/BOLETIN-HIDROLOGICO-JUNIO-2019.pdf")),
    ("2016-01-14", "oli", "Crecida de 2016", f"El pico fue de 7,88 m, el 30 de diciembre de 2015. {OBRAS}",
     ("ABC Color", "https://www.abc.com.py/edicion-impresa/locales/las-aguas-amenazan-con-inundar-el-puerto-y-la-costanera-de-asuncion-1440512.html")),
    ("1992-05-19", "tm", "Crecida de 1992", f"El pico fue de 8,55 m, en junio. {VIEJA}",
     ("Ministerio de Salud Pública", "https://www.mspbs.gov.py/dependencias/portal/adjunto/ae9496-GrandesInundacionesenelParaguay.pdf")),
    ("1983-06-04", "mss", "Crecida de 1983", f"El pico de esa crecida fue de 9,01 m, seis días antes. {VIEJA}", ("DMH", DMH_NIVELES)),
]

# sensor -> (satélite, quién lo opera, metros por píxel, cómo es el color)
SENSOR = {
    "s2": ("Sentinel-2", "programa Copernicus, ESA", 10, "color real"),
    "oli": ("Landsat 8", "USGS y NASA", 30, "color real"),
    "tm": ("Landsat 5", "USGS y NASA", 30, "color real"),
    "mss": ("Landsat 4", "USGS y NASA", 60, "color aproximado: ese satélite no tenía banda azul"),
}
