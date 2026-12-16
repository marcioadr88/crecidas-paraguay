# Visualización 3D de inundación en Asunción: datos de edificios, librerías, ejemplos y herramientas

Fecha de la investigación: 2026-12-15. Zona revisada: lat -25.20 a -25.40, lon -57.70 a -57.50.
Todo lo que está acá fue leído en la página que se cita. Lo que no pude confirmar está al final, en "No verificado".

## 1. Recomendación (leer esto primero)

**Armar el primer prototipo con CesiumJS + nuestro DEM convertido a terreno + edificios de OSM/Overture como bloques + un polígono de agua cuya altura la mueve el slider.**

Orden de preferencia de las cinco librerías comparadas:

| Puesto | Stack | Por qué queda ahí |
|---|---|---|
| 1 | **CesiumJS** | Es la única donde las tres piezas ya vienen documentadas: terreno propio desde GeoTIFF, capa mundial de edificios 3D y un polígono con altura absoluta y material de agua. El agua es un plano real: corta el terreno y tapa la parte baja de los edificios. |
| 2 | MapLibre GL JS | 100 % libre, sin cuenta ni token. El terreno propio y los edificios extruidos están documentados. El agua se "pinta" sobre el suelo según la elevación (capa `color-relief`); no es un plano que suba. Sirve como plan B rápido. |
| 3 | deck.gl | Terreno desde tiles RGB y polígonos extruidos están documentados. Poner edificios sobre el terreno depende de `TerrainExtension`, que la propia documentación marca como experimental. |
| 4 | three.js | Control total, pero no trae nada geográfico: hay que construir la malla del terreno, los edificios y la georreferencia a mano. |
| 5 | Mapbox GL JS | Licencia propietaria con cuenta obligatoria, y su documentación dice que la fuente `raster-dem` solo soporta el DEM de Mapbox. |

Motivos de la elección, con su fuente:

- Terreno propio: Cesium ion acepta un GeoTIFF de una banda y lo convierte en terreno 3D; permite elegir "Mean Sea Level" para convertir alturas al elipsoide ([guía de Cesium](https://cesium.com/learn/3d-tiling/ion-tile-terrain/)). Sin ion, `CesiumTerrainProvider.fromUrl` lee tiles quantized-mesh o heightmap alojados por nosotros ([doc](https://cesium.com/learn/cesiumjs/ref-doc/CesiumTerrainProvider.html)).
- Edificios: `Cesium.createOsmBuildingsAsync()` carga una capa mundial derivada de OpenStreetMap; cuando no hay altura la estima con 3 m por piso y mínimo 1 piso ([Cesium OSM Buildings](https://cesium.com/platform/cesium-ion/content/cesium-osm-buildings/)).
- Agua: un polígono tiene `height` y `extrudedHeight` ([PolygonGraphics](https://cesium.com/learn/cesiumjs/ref-doc/PolygonGraphics.html)) y existe un material `Water` con color, olas y velocidad ([Material](https://cesium.com/learn/cesiumjs/ref-doc/Material.html)).
- Licencia: CesiumJS es Apache 2.0, gratis para uso comercial y no comercial ([README](https://raw.githubusercontent.com/CesiumGS/cesium/main/README.md)).

Costos y límites a tener presentes:

- Cesium ion plan Community: gratis, 10 GB de almacenamiento y 15 GB/mes de streaming, **solo uso personal y no comercial**. Hace falta plan pago (desde US$149/mes) si la empresa factura más de US$50 mil al año, si es proyecto de gobierno o investigación financiada ([precios de Cesium ion](https://cesium.com/platform/cesium-ion/pricing/)).
- Si eso es un problema: generar los tiles con las herramientas libres de la sección 5 y servirlos como archivos estáticos. CesiumJS sigue siendo gratis.
- Las alturas en Cesium son relativas al elipsoide ([guía de Cesium](https://cesium.com/learn/3d-tiling/ion-tile-terrain/)). El nivel del río (7 m, 8 m, 9 m del hidrómetro) hay que pasarlo al mismo datum del DEM antes de dibujar el agua. Esa conversión no está resuelta en este documento.

Pasos del prototipo (tiempos estimados por mí, no medidos):

1. Subir el GeoTIFF del DEM a Cesium ion como "Raster Terrain". Unos 30 minutos.
2. Cargar ese terreno y `createOsmBuildingsAsync()` en una página. Unos 30 minutos.
3. Dibujar un polígono que cubra el bbox, con material `Water`, y atar su `height` al slider. De 1 a 2 horas.
4. Ajustar el datum del nivel del río contra un punto conocido. Medio día si ya se tiene la cota del cero del hidrómetro.

## 2. Datos de edificios

### Tabla comparativa

| Dataset | ¿Cubre Asunción? | ¿Tiene altura? | Licencia | Descarga |
|---|---|---|---|---|
| **OpenStreetMap** | **Sí.** Medí 364.637 edificios en el bbox (364.359 ways + 278 relations), datos OSM del 2026-12-15 | **Casi nunca.** 8.884 con `height` (2,4 %). 17.842 ways con `building:levels` (4,9 %). 8.800 tienen las dos. Solo 136 `building:part` | ODbL: hay que dar crédito y compartir igual las bases derivadas ([OSM](https://www.openstreetmap.org/copyright)) | Consulta Overpass con el bbox (medido contra el espejo `https://maps.mail.ru/osm/tools/overpass/api/interpreter`) |
| **Overture Maps – buildings** | Sí según la guía: cobertura "global". No conté cuántos hay en Asunción | Campos `height` y `num_floors` existen, pero son opcionales ([esquema](https://docs.overturemaps.org/schema/reference/buildings/building/)). No medí cuántos vienen llenos | ODbL ([guía](https://docs.overturemaps.org/guides/buildings/)) | `overturemaps download --bbox=-57.70,-25.40,-57.50,-25.20 -f geojson --type=building` ([doc](https://docs.overturemaps.org/getting-data/overturemaps-py/)). También en `s3://overturemaps-us-west-2/release/2026-11-18.0/theme=buildings/type=building/*` |
| **Microsoft Global ML Building Footprints** | **Sí.** El índice tiene 98 archivos de Paraguay. El tile `210301312` trae 340.379 huellas dentro del bbox | **No en Asunción.** En ese tile: 939.763 huellas, 0 con altura | CDLA Permissive 2.0 ([repo](https://github.com/microsoft/GlobalMLBuildingFootprints)) | Índice: `https://bfppub.blob.core.windows.net/%24web/2026-11-12/dataset-links.csv` (archivos `.csv.gz` por país y quadkey; el de Asunción pesa 77,8 MB) |
| **Google Open Buildings v3** | Sí a nivel país: "PRY Paraguay" figura en la lista | **No.** Solo polígono, confianza y Plus Code | CC BY 4.0 u ODbL, a elección ([página](https://sites.research.google/gr/open-buildings/)) | Mapa de descarga por celda S2 en la misma página, o `gs://open-buildings-data/v3/polygons_s2_level_4_gzip` |
| **Google Open Buildings 2.5D Temporal** | Sí a nivel país: "PRY Paraguay" figura en la lista | **Sí, como ráster.** Banda `building_height` en metros (0 a 100), anual 2016-2023. Resolución efectiva ~4 m. Error medio 1,5 m, medido solo en Norteamérica, Europa y Japón | CC BY 4.0 u ODbL ([página](https://sites.research.google/gr/open-buildings/temporal/)) | Earth Engine `GOOGLE/Research/open-buildings-temporal/v1` ([catálogo](https://developers.google.com/earth-engine/datasets/catalog/GOOGLE_Research_open-buildings-temporal_v1)) o Google Cloud Storage con el Colab que enlaza la página |
| **GlobalBuildingAtlas (TUM)** | Desconocido. El repo dice que apunta a cobertura global pero que algunas zonas pueden faltar o no tener altura | **Sí.** Modelos LoD1 con campo `height` y ráster GBA.Height | Polígonos de origen ODbL: ODbL. LoD1 y alturas: **CC BY-NC 4.0 (no comercial)** ([repo](https://github.com/zhu-xlab/GlobalBuildingAtlas)) | Tiles de 5°×5° en [HuggingFace GBA.LoD1](https://huggingface.co/datasets/zhu-xlab/GBA.LoD1) y [GBA.ODbLPolygon](https://huggingface.co/datasets/zhu-xlab/GBA.ODbLPolygon); alturas en [mediaTUM](https://mediatum.ub.tum.de/1782307) |
| **GHSL GHS-BUILT-H R2023A** | Sí por ser producto global ("GLOBE"). No abrí el tile de Asunción | **Sí, pero grueso.** Altura promedio por celda de **100 m**, año 2018. No es por edificio | CC BY 4.0 ([condiciones GHSL](https://human-settlement.emergency.copernicus.eu/GHSLhowToCite.php)) | [Catálogo JRC](https://data.jrc.ec.europa.eu/dataset/85005901-3a49-48dd-9d19-6261354f56fe): `https://cidportal.jrc.ec.europa.eu/ftp/jrc-opendata/GHSL/GHS_BUILT_H_GLOBE_R2023A/` |
| **Google Photorealistic 3D Tiles** | **No, según la tabla de cobertura de Google** (detalle abajo) | Sería malla 3D con textura, no bloques | Términos de Google Maps Platform, de pago | Map Tiles API con clave y facturación activa |
| **Cesium OSM Buildings** (capa lista) | Sí: capa mundial derivada de OSM, actualizada cada trimestre | Altura estimada: 3 m por piso, mínimo 1 piso, cuando OSM no trae altura | Términos de Cesium ion + atribución a OSM ([página](https://cesium.com/platform/cesium-ion/content/cesium-osm-buildings/)) | No se descarga: se transmite desde Cesium ion con una cuenta |

### Qué significa para el prototipo

- Huellas hay de sobra: OSM tiene 364.637 edificios en el bbox y Microsoft 340.379.
- Alturas reales casi no hay: OSM trae altura o pisos en cerca del 5 % de los edificios y Microsoft en ninguno.
- Para el primer prototipo alcanza con bloques de altura estimada (3 m por piso, como hace Cesium OSM Buildings).
- Para mejorar después: promediar el ráster `building_height` de Google 2.5D Temporal dentro de cada huella. Es la única fuente con altura por edificio y licencia que permite uso comercial.
- GlobalBuildingAtlas trae alturas listas, pero su licencia no permite uso comercial.

### Google Photorealistic 3D Tiles: cobertura, precio y condiciones

- **Cobertura.** La [tabla oficial de cobertura](https://developers.google.com/maps/coverage) tiene una columna "Map Tiles 2D / 3D" y otra "Maps 3D". Para **PY Paraguay** muestra un solo "⬤" en la primera y "---" en la segunda. Argentina y Brasil muestran "⬤ / ⬤" y "⬤". Leo eso como: Paraguay tiene tiles 2D y no tiene 3D.
- **Precio.** SKU "Map Tiles API: Photorealistic 3D Tiles", categoría Enterprise: 1.000 eventos gratis por mes; después US$6,00 por cada 1.000 hasta 100.000 al mes, US$5,10 hasta 500.000 ([lista de precios](https://developers.google.com/maps/billing-and-pricing/pricing)).
- **Qué se cobra.** Solo el pedido del tileset raíz; una sesión permite hasta 3 horas de tiles. Máximo 10.000 pedidos raíz por día. Requiere facturación activada ([uso y facturación](https://developers.google.com/maps/documentation/tile/usage-and-billing)).
- **Condiciones.** Prohibido guardar, cachear o usar sin conexión. Prohibido crear contenido derivado: la política nombra expresamente "construir modelos 3D o de terreno". Solo para visualizar. Se pueden superponer objetos 3D propios si no fueron extraídos de los tiles. Atribución obligatoria ([políticas](https://developers.google.com/maps/documentation/tile/policies)).

## 3. Librerías para dibujar "terreno + edificios + agua que sube"

| Librería | DEM propio: qué formato pide | Edificios extruidos | Cómo dibujar el agua a una cota | Licencia | Documentación oficial |
|---|---|---|---|---|---|
| **CesiumJS** | Tiles **quantized-mesh** o **heightmap** con `layer.json` vía `CesiumTerrainProvider.fromUrl`. **GeoTIFF** directo solo subiéndolo a Cesium ion. También un callback propio con `CustomHeightmapTerrainProvider` (sin máscara de agua ni normales) | Sí: capa Cesium OSM Buildings, o polígonos con `extrudedHeight` | Polígono con `height` igual al nivel y material `Water`. Extras: materiales `ElevationBand` y `ElevationRamp`, y recorte con `ClippingPolygonCollection` (solo WebGL 2) | Apache 2.0. Cesium ion es un servicio aparte con plan gratis no comercial | [CesiumTerrainProvider](https://cesium.com/learn/cesiumjs/ref-doc/CesiumTerrainProvider.html) · [CustomHeightmapTerrainProvider](https://cesium.com/learn/cesiumjs/ref-doc/CustomHeightmapTerrainProvider.html) · [PolygonGraphics](https://cesium.com/learn/cesiumjs/ref-doc/PolygonGraphics.html) · [Material](https://cesium.com/learn/cesiumjs/ref-doc/Material.html) · [ClippingPolygonCollection](https://cesium.com/learn/cesiumjs/ref-doc/ClippingPolygonCollection.html) |
| **MapLibre GL JS** | Tiles PNG **terrain-RGB** (`mapbox`), **Terrarium** o codificación `custom` (desde v3.4.0), como fuente `raster-dem`. No lee GeoTIFF. Hay un plugin para usar quantized-mesh como `raster-dem` | Sí: capa `fill-extrusion` con `fill-extrusion-height` y `fill-extrusion-base` en metros | Capa `color-relief` (desde v5.6.0): colorea cada píxel según la expresión `["elevation"]`. El slider cambia el umbral con `global-state`. Pinta el suelo; no es un plano | BSD 3-Clause | [Fuentes raster-dem](https://maplibre.org/maplibre-style-spec/sources/) · [Terreno](https://maplibre.org/maplibre-style-spec/terrain/) · [Capas](https://maplibre.org/maplibre-style-spec/layers/) · [Ejemplo 3D Terrain](https://maplibre.org/maplibre-gl-js/docs/examples/3d-terrain/) · [Lista de ejemplos](https://maplibre.org/maplibre-gl-js/docs/examples/) |
| **deck.gl** | Imágenes con la altura codificada en RGB, en tiles (`{z}/{x}/{y}`) o una sola imagen con `bounds`. `elevationDecoder` define la fórmula (sirve terrain-RGB y Terrarium). No lee GeoTIFF | Sí: `GeoJsonLayer` con `extruded: true` y `getElevation`. Para apoyarlos sobre el terreno: `TerrainExtension`, marcada como experimental | Polígono plano con coordenadas `[x, y, z]`, z = nivel del agua. Es un plano real | MIT | [TerrainLayer](https://deck.gl/docs/api-reference/geo-layers/terrain-layer) · [GeoJsonLayer](https://deck.gl/docs/api-reference/layers/geojson-layer) · [SolidPolygonLayer](https://deck.gl/docs/api-reference/layers/solid-polygon-layer) · [TerrainExtension](https://deck.gl/docs/api-reference/extensions/terrain-extension) |
| **three.js** | Ninguno geográfico. Hay que armar la malla a partir de los valores del DEM | A mano, extruyendo cada huella | Addon `Water`: "efecto básico de agua plana y reflectante" sobre una geometría; se mueve en el eje vertical | MIT | [Water](https://threejs.org/docs/pages/Water.html) · [LICENSE](https://raw.githubusercontent.com/mrdoob/three.js/dev/LICENSE) |
| **Mapbox GL JS** | La doc dice que `raster-dem` "solo soporta Mapbox Terrain-DEM", aunque la fuente tiene opción `encoding` (`mapbox` o `terrarium`) | Sí: `fill-extrusion`, con `fill-extrusion-height-alignment` (`terrain` o `flat`) | No encontré una función específica en lo leído | Propietaria desde v2: exige cuenta Mapbox activa. 50.000 cargas de mapa gratis al mes; después US$5,00 por 1.000 | [Terreno](https://docs.mapbox.com/style-spec/reference/terrain/) · [Fuentes](https://docs.mapbox.com/style-spec/reference/sources/) · [Capas](https://docs.mapbox.com/style-spec/reference/layers/) · [Precios](https://www.mapbox.com/pricing) · [LICENSE](https://raw.githubusercontent.com/mapbox/mapbox-gl-js/main/LICENSE.txt) |

### Cesium World Terrain en Paraguay

- La [página de Cesium World Terrain](https://cesium.com/platform/cesium-ion/content/cesium-world-terrain/) no tiene fila propia para Paraguay ni Sudamérica.
- Paraguay cae en la fila "aproximadamente entre -60 y 60 grados de latitud: **30 m a 90 m**".
- Fuentes listadas para esa franja: CGIAR SRTM, GTOPO30, SRTM.
- Conclusión: es el mismo nivel de detalle que SRTM. Para ver diferencias entre 7 m y 9 m de río hace falta nuestro propio DEM.

### Notas por librería

- **MapLibre.** La expresión `["elevation"]` devuelve la altura del píxel "sobre el datum vertical de los tiles" ([expresiones](https://maplibre.org/maplibre-style-spec/expressions/)). El umbral del agua tiene que estar en ese mismo datum.
- **MapLibre.** El ejemplo oficial de terreno 3D usa tiles de `tiles.mapterhorn.com` como `raster-dem` ([ejemplo](https://maplibre.org/maplibre-gl-js/docs/examples/3d-terrain/)).
- **deck.gl.** La malla se genera con tolerancia `meshMaxError` de 4 m por defecto ([TerrainLayer](https://deck.gl/docs/api-reference/geo-layers/terrain-layer)). Para inundación con pasos de 1 m hay que bajarla.
- **deck.gl.** La fórmula terrain-RGB es `altura = -10000 + (R*65536 + G*256 + B) * 0.1`, o sea pasos de 0,1 m ([TerrainLayer](https://deck.gl/docs/api-reference/geo-layers/terrain-layer)).

## 4. Visores públicos de inundación con slider

**Oficiales, en 2D**

- **NOAA Sea Level Rise Viewer** — https://coast.noaa.gov/slr ([ficha](https://coast.noaa.gov/digitalcoast/tools/slr.html)). Solo costa de EE. UU., hasta 10 pies sobre la marea alta promedio. Método declarado: "bañera modificada" que tiene en cuenta la variación local de mareas y la conexión hidrológica; el agua se suma sobre la pleamar media más alta (MHHW); las zonas bajas no conectadas mayores a un acre se muestran con otro símbolo; no modela cañerías ni alcantarillas ([método](https://coast.noaa.gov/data/digitalcoast/pdf/slr-inundation-methods.pdf)).
- **Climate Central Coastal Risk Screening Tool** — https://coastal.climatecentral.org/ . Mapa de "nivel de agua": el usuario fija un nivel en pies o metros y ve qué tierra queda en riesgo. Datos declarados: elevación CoastalDEM de Climate Central fuera de EE. UU. ([anuncio](https://www.climatecentral.org/news/new-coastal-risk-screening-tool-supports-sea-level-rise-and-flood-mapping-by-year-water-level-and-elevation-dataset)).
- **floodmap.net** — https://www.floodmap.net/ . Declara que "muestra toda el área por debajo de la elevación elegida" y que no muestra inundaciones reales. Datos: Mapzen, TNM, SRTM, GMTED, ETOPO1. Avisa que la elevación sola no alcanza para evaluar riesgo. Tiene un [mapa 3D](https://www.floodmap.net/3DFloodMap/) "basado solo en elevación", en el plan pago de US$9/mes.

**Código abierto, en 2D**

- **OpenLayers "Sea Level (with WebGL)"** — https://openlayers.org/en/latest/examples/webgl-sea-level.html . Carga tiles RGB con elevación, pinta de azul los píxeles en o bajo el nivel y deja transparente el resto. El slider llama a `layer.updateStyleVariables()`.
- **sea-level-explorer** — https://github.com/archimedix/sea-level-explorer . Tiles Terrarium de AWS Open Data (SRTM, ETOPO1, GMTED). El slider repinta desde caché sin descargar nada. Licencia MIT.

**En 3D**

- **Sea Level Rise 3D Map** — https://github.com/nagix/sea-level-rise-3d-map . Google Photorealistic 3D Tiles + deck.gl + three.js, con sliders de nivel del mar y hora. MIT. No sirve para Asunción si Google no tiene 3D ahí.
- **Ejemplo "flood-analysis" con CesiumJS** — https://github.com/calmound/cesium-example/blob/main/src/examples/cases/terrain/flood-analysis.ts . Un polígono cuya `height` sube con `CallbackProperty`; lista el material `Water`. El ejemplo usa terreno plano (`EllipsoidTerrainProvider`).
- **"Web 3D Flood Simulation using CesiumJS"** — https://community.cesium.com/t/web-3d-flood-simulation-using-cesiumjs/46530 . Publicación del foro de Cesium (2026-06-18) con video; dice que delimita cuencas y simula inundación en cualquier región. No explica el método.
- **"Rising Waters, 3D Worlds"** — https://talks.osgeo.org/foss4g-na-2025/talk/CLZQTB . Simulador de subida del mar con datos OSM, pero hecho en Cesium for Unity, no en navegador.

Patrón común: los que declaran método (NOAA, floodmap.net, OpenLayers, sea-level-explorer) usan "bañera": todo lo que está bajo la cota se pinta. De esos, solo NOAA agrega conexión hidrológica.

## 5. Herramientas gratis para pasar un GeoTIFF a tiles de terreno web

| Herramienta | Qué produce | Para qué librería | Licencia | Repo o doc oficial |
|---|---|---|---|---|
| **rio-rgbify** | Ráster codificado en RGB; escribe tiles directo a `.mbtiles` (PNG o WebP), con valor base, intervalo y zoom mínimo/máximo | MapLibre, deck.gl, Mapbox (terrain-RGB) | MIT | https://github.com/mapbox/rio-rgbify |
| **gdal2tiles** | Carpeta de tiles TMS de imagen. **Ojo:** recorta todo a 8 bits ("Byte"), así que no sirve para elevación cruda. Sirve para imagen o sombreado, o después de codificar en RGB | Capas de imagen | Ver doc de GDAL | https://gdal.org/en/stable/programs/gdal2tiles.html |
| **Cesium Terrain Builder** (`ctb-tile`) | Tiles de terreno comprimidos (formato heightmap) desde cualquier ráster GDAL | CesiumJS | No detectada por GitHub | https://github.com/geo-data/cesium-terrain-builder |
| **ctb-quantized-mesh** (Docker de TUM) | Igual que el anterior, con salida **quantized-mesh**; usa el fork de ahuarte47 | CesiumJS | Apache 2.0 | https://github.com/tum-gis/cesium-terrain-builder-docker |
| **CTOD** | Servidor que genera quantized-mesh al vuelo desde un Cloud Optimized GeoTIFF, con `layer.json`; también puede generar caché | CesiumJS | MIT | https://github.com/sogelink-research/ctod |
| **quantized-mesh-encoder** | Librería Python que codifica una malla a quantized-mesh; la malla hay que generarla antes (por ejemplo con pydelatin) | CesiumJS, deck.gl | MIT | https://github.com/kylebarron/quantized-mesh-encoder |
| **Cesium ion** (servicio, no es software libre) | Sube el GeoTIFF y lo convierte solo; reproyecta a EPSG:4326 y convierte nivel del mar a elipsoide | CesiumJS | Plan gratis: 10 GB, no comercial | https://cesium.com/learn/3d-tiling/ion-tile-terrain/ |

Última actividad en GitHub al 2026-12-15: rio-rgbify 2026-06, quantized-mesh-encoder 2026-10, CTOD 2024-09, Cesium Terrain Builder y su Docker 2023.

## No verificado

**Edificios**

- Google 3D en Asunción: la tabla de Google es por país. Que un solo "⬤" signifique "solo 2D" es mi lectura del encabezado; la leyenda no lo dice con esas palabras. No abrí ningún mapa de cobertura por ciudad ni probé la API.
- Overture: no medí cuántos edificios de Asunción traen `height` o `num_floors`. Como sus fuentes ahí son OSM, Microsoft y Google, espero pocos, pero es una suposición.
- GlobalBuildingAtlas: no abrí el visor ni los tiles de Asunción; no sé si hay alturas ni qué calidad tienen.
- Google Open Buildings v3 y 2.5D Temporal: confirmé "Paraguay" en la lista de países, no abrí los datos de Asunción. Google avisa que la altura en el Sur Global solo se evaluó de forma cualitativa.
- GHS-BUILT-H: no abrí el tile de Asunción.
- Microsoft: revisé el tile `210301312`, que no cubre la franja oeste del bbox (lon -57,70 a -57,66).
- OSM: el conteo de `building:levels` es solo de ways y no exige la etiqueta `building`. Las consultas a los servidores Overpass principales fallaron por saturación; los números salen de un espejo.

**Librerías**

- No probé ninguna librería. Todo sale de la documentación.
- MapLibre: no confirmé que la capa `color-relief` se vea bien sobre terreno 3D, ni que acepte `step` (la doc solo menciona `interpolate`). Que los `fill-extrusion` se apoyen sobre el terreno lo deduzco de una línea del changelog.
- Mapbox GL JS: no probé cargar tiles terrain-RGB propios. La doc dice que no está soportado.
- deck.gl: no probé edificios extruidos junto con `TerrainExtension`.
- CesiumJS: no probé el rendimiento del material `Water` con un polígono del tamaño de la ciudad.
- three.js: no investigué cómo leer un GeoTIFF en el navegador.
- Mapterhorn: no revisé qué resolución tiene en Paraguay.

**Visores y herramientas**

- Climate Central: no pude leer su metodología dentro del visor (la página carga por JavaScript). No confirmé si aplica conexión hidrológica.
- floodmap.net: no sé qué motor 3D usa.
- Licencias de Cesium Terrain Builder y de GDAL: GitHub no las clasifica y no abrí los archivos de licencia.
- Parámetros de rio-rgbify para terrain-RGB estándar (base -10000, intervalo 0,1): los deduzco de la fórmula, no los probé.

**General**

- Los tiempos de los pasos del prototipo son estimaciones mías.
- La conversión entre el cero del hidrómetro, el datum del DEM y el elipsoide no se investigó acá.
