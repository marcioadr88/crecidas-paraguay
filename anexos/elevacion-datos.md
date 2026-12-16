# Datos de elevación para Asunción (lat -25,20 a -25,40; lon -57,70 a -57,50)

Fecha de consulta de todas las fuentes: 2026-12-15. Tile de 1°×1° que cubre toda la ciudad: **S26 W058** (esquina suroeste 26°S, 58°O).

## Primer paso (5 minutos)

1. Bajar FABDEM (2,1 GB, sin login): `https://data.bris.ac.uk/datasets/s5hqmjcdj8yo2ibzi9b4ew3sn/S30W060-S20W050_FABDEM_V1-2.zip`
2. Bajar el tile Copernicus GLO-30 para comparar (sin login): `https://copernicus-dem-30m.s3.amazonaws.com/Copernicus_DSM_COG_10_S26_00_W058_00_DEM/Copernicus_DSM_COG_10_S26_00_W058_00_DEM.tif`
3. Pedir por nota el MDT local de 1 m (ver sección 3, fila 1). Es el único dato con precisión acorde a pasos de 1 m.

## Lo más importante

- **Ningún DEM global gratuito garantiza pasos de 1 m.** El mejor validado en ciudad (FABDEM) tiene error absoluto medio de 1,12 m y error al 90 % de 2,39 m en zonas urbanas ([Hawker et al. 2022, Tabla 1](https://iopscience.iop.org/article/10.1088/1748-9326/ac4d4f)).
- **Existe un MDT local de 1 m** que cubre el río y los Bañados, hecho por IH Cantabria para el BID/MOPC. No está publicado para descarga ([BID, IDB-TN-02494, sección 3.3](https://publications.iadb.org/publications/spanish/document/Riesgo-de-inundacion-en-banados-de-Asuncion-efectos-del-cambio-climatico.pdf)).
- **Las cotas locales y los DEM globales no usan la misma referencia de altura.** Diferencia estimada en un solo punto: la cota local queda unos **0,8 m por encima** de la altura EGM2008 (cálculo propio, sección 5).
- **El cero de la regla del Puerto de Asunción está en la cota 54,04 m** (valor histórico); una medición de 2024 dio 54,1073 m ([CEMIT-UNA](https://cemit.una.py/verificaron-valor-de-la-cota-cero-del-rio-paraguay/)).
- **DeltaDTM no cubre Asunción** (verificado en su índice de tiles, sección 1).

---

## 1. DEM globales: tabla comparativa

Abreviaturas: DSM = modelo de superficie (incluye edificios y árboles). DTM = modelo de terreno (suelo desnudo). LE90 = el 90 % de los puntos tiene un error menor que ese valor. MAE = error absoluto medio. RMSE = raíz del error cuadrático medio.

| Dataset | Resolución | Precisión vertical documentada | Datum vertical | DSM / DTM | Licencia | Descarga para S26 W058 |
|---|---|---|---|---|---|---|
| **Copernicus GLO-30** | 1″ (~30 m) | Absoluta < 4 m LE90; relativa < 2 m en pendiente ≤ 20 % ([Product Handbook I6.1, Tabla 1](https://dataspace.copernicus.eu/sites/default/files/media/files/2026-10/geo1988-copernicusdem-spe-002_producthandbook_i6.1.pdf)). En zonas urbanas: MAE 1,61 m ([Hawker 2022](https://iopscience.iop.org/article/10.1088/1748-9326/ac4d4f)) | EGM2008 (EPSG 3855) | DSM ([readme AWS](https://copernicus-dem-30m.s3.amazonaws.com/readme.html)) | Gratis para el público general bajo la licencia Copernicus ([readme AWS](https://copernicus-dem-30m.s3.amazonaws.com/readme.html)) | Sin login: `https://copernicus-dem-30m.s3.amazonaws.com/Copernicus_DSM_COG_10_S26_00_W058_00_DEM/Copernicus_DSM_COG_10_S26_00_W058_00_DEM.tif` (respondió HTTP 200). Con registro: [Copernicus Data Space](https://dataspace.copernicus.eu/explore-data/data-collections/copernicus-contributing-missions/collections-description/COP-DEM) |
| **Copernicus GLO-90** | 3″ (~90 m) | Misma especificación que GLO-30 (mismo Handbook) | EGM2008 | DSM | Igual que GLO-30 | Sin login: `https://copernicus-dem-90m.s3.amazonaws.com/Copernicus_DSM_COG_30_S26_00_W058_00_DEM/Copernicus_DSM_COG_30_S26_00_W058_00_DEM.tif` (HTTP 200) |
| **FABDEM V1-2** | 1″ (~30 m) | Urbano: MAE 1,12 m, RMSE 2,33 m, error 90 % 2,39 m, 86 % de celdas con error < 2 m. Planicie de inundación (contra ICESat-2): MAE 2,03 m ([Hawker 2022, Tablas 1 y 2](https://iopscience.iop.org/article/10.1088/1748-9326/ac4d4f)) | EGM2008 (EPSG 3855) ([readme](https://data.bris.ac.uk/datasets/s5hqmjcdj8yo2ibzi9b4ew3sn/readme.txt)) | DTM (Copernicus con edificios y árboles removidos) | CC BY-NC-SA 4.0: no comercial ([readme](https://data.bris.ac.uk/datasets/s5hqmjcdj8yo2ibzi9b4ew3sn/readme.txt)) | Sin login: `https://data.bris.ac.uk/datasets/s5hqmjcdj8yo2ibzi9b4ew3sn/S30W060-S20W050_FABDEM_V1-2.zip` (HTTP 200, 2,1 GB). Dentro, el tile sería `S26W058_FABDEM_V1-2.tif` [INFERENCIA por la regla de nombres del readme] |
| **FathomDEM v1-0** | 30 m | El artículo dice que sus errores son "frecuentemente alrededor de la mitad" de los de FABDEM y que tiene RMSE < 2 m en 15 de 23 tipos de paisaje ([Uhe et al. 2025](https://iopscience.iop.org/article/10.1088/1748-9326/ada972)) | EGM2008 (EPSG 3855); unidades en **cm** ([Zenodo](https://zenodo.org/records/14523356)) | DTM | CC BY-NC-SA 4.0: no comercial | **Archivos restringidos.** Hay que iniciar sesión en Zenodo y pedir acceso (piden correo académico): [zenodo.org/records/14523356](https://zenodo.org/records/14523356) (Américas). Tile `s26w058.tif` [INFERENCIA por el ejemplo `n45e002.tif`] dentro de un zip de 30°×30° |
| **NASADEM_HGT v001** (y SRTMGL1 v003) | 1″ (~30 m) | Especificación SRTM: < 16 m LE90 absoluto; evaluaciones: "generalmente menor a 8 m" en zonas con poca vegetación ([NASADEM User Guide v1.3](https://lpdaac.usgs.gov/documents/2237/NASADEM_User_Guide_V13.pdf)) | EGM96 (capa `hgt`); la capa SRTM-only va sobre elipsoide WGS84 (misma guía) | DSM (radar del año 2000) | Política de datos abiertos de NASA | **Requiere cuenta Earthdata** (la descarga redirige a urs.earthdata.nasa.gov). Granules confirmados en el catálogo CMR: `NASADEM_HGT_s26w058.zip` en `https://data.lpdaac.earthdatacloud.nasa.gov/lp-prod-protected/NASADEM_HGT.001/NASADEM_HGT_s26w058/NASADEM_HGT_s26w058.zip` y `S26W058.SRTMGL1.hgt.zip` |
| **ALOS AW3D30 v4.1** | 1″ (~30 m) | Objetivo de 5 m RMSE en altura ([Tadono et al. 2014](https://isprs-annals.copernicus.org/articles/II-4/71/2014/isprsannals-II-4-71-2014.pdf)) | EGM96 (altura sobre el nivel del mar convertida desde elipsoide) ([descripción del producto](https://object.cloud.sdsc.edu/v1/AUTH_opentopography/www/metadata/AW3D30_Metadata.pdf)) | DSM (óptico, 2006-2011) | Gratis con registro; Términos de Uso de JAXA ([página DOI](https://eolp.jaxa.jp/research/ALOS_Global_DSM_dataset.html)) | **El sitio de JAXA/EORC está caído** por un acceso no autorizado ([aviso de JAXA del 2026-12-09](https://earth.jaxa.jp/service-status/)). Alternativa: [OpenTopography](https://portal.opentopography.org/datasetMetadata?otCollectionID=OT.112016.4326.2) (versión 3.2). Tile `ALPSMLC30_S026W058_DSM.tif` [INFERENCIA por la regla de nombres] |
| **MERIT DEM v1.0.3** | 3″ (~90 m) | El 58 % de la tierra queda con error < 2 m ([página MERIT](https://global-hydrodynamics.github.io/MERIT_DEM/)). En zonas urbanas: MAE 3,59 m ([Hawker 2022](https://iopscience.iop.org/article/10.1088/1748-9326/ac4d4f)) | EGM96 | Terreno corregido (quita ruido y sesgo de árboles; no menciona edificios) | Doble: CC BY-NC 4.0 u ODbL 1.0 | Registro por formulario de Google; envían contraseña por correo: [página MERIT](https://global-hydrodynamics.github.io/MERIT_DEM/). Tile de 5° `s30w060_dem.tif` [INFERENCIA por la regla de nombres] |
| **TanDEM-X 30 m EDEM** | 1″ (~30 m) | Meta de misión: < 10 m LE90 absoluto. DLR indica error absoluto de "alrededor de 1 m" ([guía DLR](https://geoservice.dlr.de/web/dataguide/tdm30)) | Dos capas: elipsoide WGS84 y EGM2008 | DSM | Solo uso científico y no comercial ([guía DLR](https://geoservice.dlr.de/web/dataguide/tdm30)) | Registro propio en `https://sso.eoc.dlr.de/tdm30-edited/selfservice/register`, luego `https://download.geoservice.dlr.de/TDM30_EDEM/files/`. Archivo `TDM1_EDEM_10_S26W058.zip` [INFERENCIA por la regla de nombres] |
| **TanDEM-X 12 m** | 0,4″ (~12 m) | < 10 m LE90 absoluto y 2 m relativo (pendiente ≤ 20 %) como especificación; en la práctica "aproximadamente 2 m" ([Product Specification v4.0](https://tandemx-science.dlr.de/pdfs/TD-GS-PS-0021_DEM-Product-Specification_v4.0.pdf)) | Elipsoide WGS84 | DSM | Científico, por propuesta | No se descarga libremente. Propuesta científica en `https://tandemx-science.dlr.de`; contacto tandemx-science@dlr.de. Versión comercial: Airbus WorldDEM ([guía DLR](https://geoservice.dlr.de/web/dataguide/tdm30)) |
| **DeltaDTM v1.1** | 1″ (~30 m) | MAE 0,45 m global ([artículo](https://doi.org/10.1038/s41597-024-03091-9)) | EGM2008 | DTM | CC BY 4.0 | **No cubre Asunción.** Solo zonas costeras, recortado a 30 m sobre EGM2008 ([README](https://data.4tu.nl/datasets/1da2e70f-6c4d-4b03-86bd-b53e789cc629)). Bajé el índice `deltadtm_v1_1.vrt` (3 MB) y no contiene ningún tile `S26W058` |

### Otros DEM que aparecieron en la búsqueda

| Dataset | Qué es | Licencia | Acceso |
|---|---|---|---|
| **ANADEM** | DTM de 30 m para Sudamérica. Quita el sesgo de vegetación de Copernicus GLO-30. Lo hizo la agencia de aguas de Brasil con la UFRGS | CC BY 4.0 | [OpenTopography](https://portal.opentopography.org/datasetMetadata?otCollectionID=OT.082025.4674.1). Su catálogo lo lista para el área de Asunción |
| **GEDTM30 v1.2** | DTM global de 30 m. Fusiona Copernicus y AW3D30, ajustado con ICESat-2 y GEDI | CC BY 4.0 | [OpenTopography](https://portal.opentopography.org/datasetMetadata?otCollectionID=OT.082025.4326.1). También listado para el área |
| **"ALOS 12,5 m"** (ALOS PALSAR RTC) | No es una medición de 12,5 m. ASF dice que esos productos se generan a partir de DEM existentes (NED en EE. UU., SRTM de 30 m en el resto) | — | [Documentación ASF](https://docs.asf.alaska.edu/datasets/palsar). El estudio del BID lo usó como relleno |

---

## 2. Qué significa esto para un mapa con pasos de 1 m

- La franja de interés va de la cota 61 a la 63 (lecturas de 7 a 9 m sobre un cero de 54,04 m). Son 2 m de rango vertical.
- El error del mejor DEM global en ciudad (MAE 1,12 m; 90 % 2,39 m) es del mismo tamaño que ese rango.
- Un DSM (Copernicus, AW3D30, NASADEM, TanDEM-X) marca techos y copas de árboles: en barrios densos subestima la zona inundada.
- Conclusión: con datos globales el mapa sirve como **orientación por zonas**, no como límite calle por calle. Para precisión de 1 m hace falta el MDT local.

---

## 3. Fuentes locales y nacionales

| # | Fuente | ¿Existe? | Qué es | Acceso | A quién pedir |
|---|---|---|---|---|---|
| 1 | **MDT combinado de 1 m (BID – IH Cantabria – MOPC; nota técnica del BID de abril de 2023)** | Sí | MDT de 1 m de píxel. El área de estudio del río va de Villa Hayes a Villeta (unos 65 km) con unos 5 km a cada margen: 660 km². Combina las filas 2 y 3, batimetría y relleno global ([BID IDB-TN-02494, sección 3.3](https://publications.iadb.org/publications/spanish/document/Riesgo-de-inundacion-en-banados-de-Asuncion-efectos-del-cambio-climatico.pdf)) | No publicado. El informe del MOPC lista "Anejo 2 - Modelo digital del terreno" y "Anejo 3 - Aerofotogrametría" ([Informe de riesgos PR-T1243](https://prvtacumbu.mopc.gov.py/static/pdf/componente2/InformeRiesgos.pdf)) | MOPC (Programa Bañado Sur – Barrio Tacumbú) y BID Paraguay |
| 2 | **MDT de detalle Bañado Norte y Bañado Sur, 0,3 m** | Sí | Fotogrametría aérea hecha para el mismo proyecto (misma fuente, Figuras 15 y 16) | No publicado | MOPC / BID |
| 3 | **Curvas de nivel 2012, cada 1 m, área de Asunción** | Sí, según el BID | Hechas por Nippon Koei para el Plan Maestro de Alcantarillado (misma fuente, sección 3.3). ESSAP confirma el Plan ([ESSAP](https://www.essap.com.py/proyectos/plan-maestro-de-alcantarillado-para-el-gran-asuncion/)) | No encontré descarga | ESSAP, tel. +595 21 729 0007 |
| 4 | **MDT con dron, Bañado Sur – Tacumbú – Laguna Yrupé (MOPC, dic. 2019)** | Sí | Ortomosaico de 7 cm y MDT en GeoTIFF. Cotas en "nivel medio del mar" desde el mojón MR2 de DISERGEMIL ([Estudios complementarios, ago. 2020](https://prvtacumbu.mopc.gov.py/static/pdf/componente2/Analisishidraulico.pdf)) | No publicado | MOPC |
| 5 | **Relevamiento con VANT Itaipú – MOPC (2015)** | Sí | Unas 3.100 ha entre los arroyos Itay y Abay (Asunción, M. R. Alonso, Limpio, Luque). Nube de puntos, fotos y modelo de superficie ([Itaipú](https://www.itaipu.gov.py/noticias/institucional/acto-de-entrega-de-trabajos-de-relevamiento-y-estudios-de-factibilidad-al-mopc)) | No publicado | MOPC / Itaipú Binacional |
| 6 | **DISERGEMIL** | Sí | Vende cartas topográficas 1:50.000 (42.170 Gs) y 1:100.000 (421.740 Gs), mapa Gran Asunción 1:20.000 y "Punto de Control Geodésico" (126.510 Gs) ([lista de productos](https://ffmm.mil.py/disergemil/lista-de-productos/)). Es el custodio del tema "Elevación/profundidad" según el INE ([presentación en CEPAL](https://www.cepal.org/sites/default/files/presentations/gsgf_ine-paraguay_cuba2024.pdf)) | Compra presencial. No vi descarga digital | Av. Gral. Artigas 920; +595 971 388 209; disergemil@ffmm.mil.py |
| 7 | **Municipalidad de Asunción** | Sin elevación | El "Mapa en capas" (zip de 14,8 MB) trae barrios, calles, lotes, manzanas y zonas catastrales. Lo abrí: no trae curvas de nivel ([página](https://www.asuncion.gov.py/mapa-descargable-de-la-ciudad-de-asuncion)). El servicio ArcGIS tampoco; sí trae "Cauces Hídricos" y "Río Paraguay" ([MapServer](https://www.asuncion.gov.py/arcgis/rest/services/Mapas/Mapa_Base/MapServer)) | Descarga libre | Dirección de Catastro |
| 8 | **INE (ex DGEEC)** | Sin elevación propia | Cartografía censal 2022: departamentos, distritos, barrios, manzanas, vías, hidrografía ([INE](https://www.ine.gov.py/microdatos/cartografia-digital-2022.php)). Su GeoNode tiene una copia del tile Copernicus (`copernicus_dsm_10_s26_00_w058_00_dem`), un ráster `dem_py` sin metadatos y una capa de inundación fluvial de 100 años tomada de JRC/GloFAS ([geonode.ine.gov.py](https://geonode.ine.gov.py/)) | Descarga libre | info@ine.gov.py |
| 9 | **Geoportal Nacional** | Sin elevación | 87 recursos; ninguno con "dem", "curva", "nivel", "elevación" ni "lidar" en el título. Hay dos capas `area_inundable` subidas por usuarios en octubre de 2026 ([geoportal.paraguay.gov.py](https://geoportal.paraguay.gov.py/catalogue/)) | Libre | — |
| 10 | **Banco Mundial – Deltares (2020)** | Sin DEM local | Usó elevaciones "derivadas de floodmap.net" ([informe](https://documents1.worldbank.org/curated/en/626331603964881341/pdf/Sistema-de-Apoyo-a-la-Toma-de-Decisions-para-la-Reducci%C3%B3n-del-Riesgo-de-Inundaci%C3%B3n-en-el-Marco-del-Plan-Maestro-de-la-Franja-Costera-PMFC-de-Asunci%C3%B3n.pdf)) | — | — |
| 11 | **Banco Mundial – MOPC, Resiliencia Urbana de la Franja Costera** | Planificado | El marco ambiental prevé un "Programa de modelado, sedimentología y topobatimetría del río Paraguay" ([MGAS 2024](https://mopc.gov.py/uplmoo9eib8eefou3ooze4y/2024/07/MGAS-_-Paraguay-Febrero-2024_-sersion-3.pdf)) | Sin datos publicados | MOPC |
| 12 | **UNA (CEMIT, FIUNA)** | Sin DEM | Midieron en 2024 la cota del cero de la regla del puerto, con coordenadas de puntos de control ([informe](https://cemit.una.py/wp-content/uploads/2024/10/InformeCeroHidroAsuncion_Prueba.pdf)). Un artículo de la UNA sobre inundaciones usa SRTM ([SciELO](https://scielo.iics.una.py/scielo.php?pid=S2709-08172022000200016&script=sci_arttext)) | PDF libre | CEMIT-UNA |
| 13 | **Universidad Católica (CTA)** | Sin DEM propio | Una tesis de maestría sacó curvas cada 1 m (cota 54 a 64) desde SRTM de 30 m y recomienda vuelos de dron ([tesis](https://www.conacyt.gov.py/sites/default/files/Tesis_Ricardo_Pereira.pdf)) | PDF libre | — |
| 14 | **JICA** | Sí (informes) | "Storm Drainage System Improvement Project in Asunción City", 1987 ([openjicareport](https://openjicareport.jica.go.jp/pdf/10302560_01.pdf)). PDF escaneado: no pude leer si trae topografía | PDF libre | — |
| 15 | **OpenTopography** | Sin LiDAR | Su catálogo no devuelve ninguna nube de puntos para el área de Asunción (consulta a `portal.opentopography.org/API/otCatalog`) | — | — |

Datos de referencia que salen de estas fuentes:

- Los rellenos de la Franja Costera se hacen "hasta la cota +64 m" ([BID IDB-TN-02494](https://publications.iadb.org/publications/spanish/document/Riesgo-de-inundacion-en-banados-de-Asuncion-efectos-del-cambio-climatico.pdf)).
- "Toda área por debajo de la cota 64 es considerada inundable" ([MGAS 2024](https://mopc.gov.py/uplmoo9eib8eefou3ooze4y/2024/07/MGAS-_-Paraguay-Febrero-2024_-sersion-3.pdf)).
- El mismo MGAS dice que el máximo de 1983 fue 9,07 m y "corresponde a la cota 63,05". Con un cero de 54,04 m eso daría 63,11 m. Las cifras no cierran entre sí.

---

## 4. Altimetría láser satelital para verificar un DEM

| Producto | Cobertura sobre Asunción | Qué mide | Referencia de altura | Acceso |
|---|---|---|---|---|
| **ICESat-2 ATL08 v007** | 89 archivos cruzan el recuadro de la ciudad; el más reciente listado es del 2026-07-19 (consulta al catálogo CMR de NASA) | Altura del terreno en segmentos de 100 m a lo largo de la traza. Órbita que se repite cada 91 días ([User Guide v007](https://nsidc.org/sites/default/files/documents/user-guide/atl08-v007-userguide.pdf)) | **Elipsoide WGS84** ([diccionario de datos](https://nsidc.org/sites/default/files/documents/technical-reference/icesat2_atl08_data_dict_v007.pdf)). Hay que restar el geoide para comparar con un DEM | Gratis con cuenta Earthdata: [nsidc.org/data/atl08/versions/7](https://nsidc.org/data/atl08/versions/7) |
| **GEDI L2A v002** | 84 archivos cruzan el recuadro; el más reciente listado es del 2025-06-28 (CMR). GEDI cubre de 51,6°N a 51,6°S | Elevación del suelo y altura de vegetación; huella promedio de 25 m (resumen del producto en CMR, `short_name=GEDI02_A`) | No verificado | LP DAAC, con cuenta Earthdata. Ejemplo de ruta: `https://data.lpdaac.earthdatacloud.nasa.gov/lp-prod-protected/GEDI02_A.002/...` |

Consulta usada (devuelve la lista de archivos): `https://cmr.earthdata.nasa.gov/search/granules.json?short_name=ATL08&bounding_box=-57.70,-25.40,-57.50,-25.20`

Uso sugerido: comparar los puntos de terreno de ATL08 con el DEM elegido en calles y espacios abiertos. Así se obtiene el sesgo real del DEM en Asunción.

---

## 5. Datum vertical de Paraguay

### Qué referencia usan las cotas oficiales

- **No encontré una definición oficial publicada.** Cuatro fuentes lo confirman:
  - La tabla de SIRGAS de marcos nacionales tiene la fila de Paraguay vacía en "Marco de Referencia Vertical" y en "Modelo de Geoide" ([SIRGAS](https://sirgas.ipgh.org/densificaciones-nacionales)).
  - El IGN de Argentina: "con respecto al origen vertical de la República del Paraguay, actualmente no se cuenta con información oficial acerca del método utilizado para determinar dicho origen" ([IGN](https://www.ign.gob.ar/NuestrasActividades/Geodesia/Nivelacion/Vinculaciones)).
  - El reporte SIRGAS GT-III de 2005, en Paraguay: "(No se dispone de información)"; solo lista la estación PA-1 en 25°16′S, 57°36′O ([SIRGAS Boletín 9](https://sirgas.ipgh.org/docs/Boletines/Bol09/23_Sanchez_ReporteGTIII.pdf)).
  - El registro EPSG no devuelve ningún sistema vertical al buscar "Paraguay" (`https://apps.epsg.org/api/v1/CoordRefSystem/?keywords=Paraguay`).
- **En la práctica** los proyectos usan "msnm" o "nivel medio del mar" arrastrado desde mojones de DISERGEMIL:
  - Un estudio del MOPC dice que el cero hidrométrico de Asunción es 54,04 msnm "referido al mareógrafo de Mar del Plata = 0" y que es el "mismo Sistema de Referencia de la Red de Nivelación Geométrica de Primer Orden" ([MOPC 2020, secciones 3 y 4.2](https://prvtacumbu.mopc.gov.py/static/pdf/componente2/Analisishidraulico.pdf)).
  - CEMIT-UNA partió del mojón RM #2 de DISERGEMIL ([informe 2024](https://cemit.una.py/wp-content/uploads/2024/10/InformeCeroHidroAsuncion_Prueba.pdf)).

### Diferencia con EGM96 / EGM2008

- **No encontré ningún valor publicado.**
- **Estimación propia con un solo punto [INFERENCIA]:**

| Dato del mojón RM #2 de DISERGEMIL (25°16′43,476″S, 57°36′50,054″O) | Valor | Fuente |
|---|---|---|
| Altura sobre el elipsoide | 93,83 m | [Informe CEMIT 2024, Tabla 1](https://cemit.una.py/wp-content/uploads/2024/10/InformeCeroHidroAsuncion_Prueba.pdf) |
| Cota oficial "NMM" | 78,651 m | Mismo informe |
| Ondulación del geoide EGM2008 en ese punto | 15,9724 m | [GeoidEval](https://geographiclib.sourceforge.io/cgi-bin/GeoidEval?input=-25.278743+-57.613904) |
| Ondulación EGM96 | 15,9330 m | Mismo cálculo |
| Altura EGM2008 = 93,83 − 15,97 | 77,86 m | Cálculo |
| **Cota local − altura EGM2008** | **+0,79 m** | Cálculo |
| **Cota local − altura EGM96** | **+0,75 m** | Cálculo |

- Consecuencia práctica [INFERENCIA]: para cruzar una lectura de la regla con un DEM en EGM2008, el nivel del agua sería 54,04 + lectura − 0,79.

| Lectura en la regla | Cota local (cero 54,04 m) | Altura aproximada en EGM2008 |
|---|---|---|
| 7 m | 61,04 m | 60,25 m |
| 8 m | 62,04 m | 61,25 m |
| 9 m | 63,04 m | 62,25 m |

- Límites de esta estimación: sale de un único mojón y la altura elipsoidal está publicada con dos decimales. Hay que confirmarla con la monografía del mojón (DISERGEMIL) o con ICESat-2 sobre el río.
- Comprobación de la lectura de la tabla: la "cota geoide" de 76,48 m del informe coincide con el modelo antiguo EGM84 (93,83 − 17,35 = 76,48; GeoidEval da 17,3527 m para EGM84).

---

## 6. Recomendación: los 2 mejores datasets para un mapa con pasos de 1 m

**1.º MDT local combinado de 1 m (BID – IH Cantabria – MOPC).**
- Motivo: es el único con resolución y origen (fotogrametría de 0,3 m en los Bañados más curvas de 1 m en la ciudad) acordes a pasos de 1 m. Ya está en cotas locales, las mismas de la regla del puerto.
- Contra: no se descarga. Hay que pedirlo al MOPC o al BID. Plazo desconocido.

**2.º FABDEM V1-2.**
- Motivo: es terreno desnudo, tiene validación publicada en zonas urbanas (MAE 1,12 m), se baja hoy sin login y usa EGM2008 igual que Copernicus.
- Contra: licencia no comercial. Su error es del tamaño del paso de 1 m, así que el resultado es orientativo.
- Reemplazo si aprueban el acceso: FathomDEM v1-0, que según su artículo tiene cerca de la mitad del error de FABDEM.

Complementos: Copernicus GLO-30 como comparación (muestra el efecto de edificios) e ICESat-2 ATL08 para medir el sesgo del DEM en Asunción.

---

## 7. No verificado

- La precisión de cualquiera de estos DEM **en Asunción**. Todas las cifras son globales o de otros países.
- Las cifras de precisión de ANADEM y de GEDTM30 (solo abrí sus fichas en OpenTopography).
- La referencia de altura de GEDI L2A.
- Los nombres exactos de los archivos marcados [INFERENCIA] (FABDEM interno, FathomDEM, AW3D30, MERIT, TanDEM-X EDEM).
- Si el MDT de 1 m y los MDT de 0,3 m se entregan a terceros, y bajo qué condiciones.
- La extensión exacta del MDT de 1 m (el informe da el área de estudio, no el recuadro del ráster) y su año de vuelo.
- Quién guarda hoy las curvas de nivel de Nippon Koei de 2012 (¿ESSAP o MOPC?) y qué área exacta cubren.
- El intervalo de curvas de nivel de las cartas 1:50.000 de DISERGEMIL y si existen en formato digital.
- Si existe un relevamiento LiDAR aéreo de Asunción. No encontré ninguno; solo fotogrametría con dron.
- datos.gov.py: el sitio mostraba "Mantenimiento" y no pude buscar.
- datos.asuncion.gov.py: existe, pero no pude listar su contenido.
- Servicio Nacional de Catastro: su visor (`https://www.catastro.gov.py/visor?snc=geo`) necesita JavaScript y no lo inspeccioné.
- PTI y Facultad Politécnica de la UNA: no encontré productos de elevación de Asunción.
- El contenido de las capas `area_inundable` del Geoportal Nacional y del ráster `dem_py` del INE.
- Si las condiciones de la licencia Copernicus permiten uso comercial (no leí el texto de la licencia).
- El origen real de la red de nivelación paraguaya. La frase "referido al mareógrafo de Mar del Plata" sale de un informe de consultoría del MOPC, no de DISERGEMIL.
- La diferencia de +0,79 m entre cota local y EGM2008: es un cálculo propio con un solo punto.
- Si TanDEM-X 12 m se concede para un proyecto no académico.

## 8. Cómo se verificó

- Abrí cada página o PDF citado y busqué la frase o el número en el texto.
- Comprobé que los enlaces de descarga existen pidiendo solo la cabecera (sin bajar los datos): Copernicus GLO-30 y GLO-90, FABDEM, NASADEM.
- Consulté los catálogos por su API: CMR de NASA (NASADEM, SRTM, ATL08, GEDI), OpenTopography, GeoNode del INE y Geoportal Nacional.
- Archivos pequeños que sí bajé para inspeccionar y luego borré: índice de DeltaDTM (3 MB) y el zip de capas de la Municipalidad (15 MB).
