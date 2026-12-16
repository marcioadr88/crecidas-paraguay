# Dónde hay imágenes o agua observada de la crecida de diciembre de 2026

Revisado el 15-12-2026. Zona: longitud -57,72 a -57,50, latitud -25,40 a -25,18.

## Qué sirve hoy

| Fuente | Qué da | Cada cuánto pasa | Límite | ¿Se puede republicar? |
|---|---|---|---|---|
| **Sentinel-1 RTC** (radar), vía [Planetary Computer](https://planetarycomputer.microsoft.com/dataset/sentinel-1-rtc) | Radar de 10 m. Atraviesa las nubes | 5 a 7 días: órbitas 68 y 141 de Sentinel-1C | No distingue el agua entre casas ni bajo árboles | Sí, con crédito a Copernicus |
| **Sentinel-2 L2A** (óptico), vía [Planetary Computer](https://planetarycomputer.microsoft.com/dataset/sentinel-2-l2a) | Foto de 10 m | 2 a 3 días | Nubes | Sí, con crédito a Copernicus |
| **Copernicus GFM** | Agua e inundación ya calculadas con Sentinel-1, 20 m | Igual que Sentinel-1 | Deja sin dato el 72 % de la zona, incluida la ciudad | Sí, incluso uso comercial, con crédito a CEMS |
| **NASA OPERA DSWx** | Agua ya calculada, 30 m, radar (S1) y óptico (HLS) | Igual que sus satélites | Pide cuenta gratis de Earthdata | No revisado |

Es lo que usa este proyecto: Sentinel-1 y Sentinel-2 directos. GFM queda como contraste oficial.

## Pasadas sobre Asunción durante la subida

Lecturas del hidrómetro: [DMH](https://www.meteorologia.gov.py/nivel-rio/vermas_convencional.php?code=2000086218). Listado obtenido del catálogo STAC de Planetary Computer.

| Fecha | Río | Sensor | Estado |
|---|---|---|---|
| 13-11-2026 | 1,92 m | Sentinel-2 y Sentinel-1 | Sin nubes. Única fecha con óptico y radar el mismo día |
| 18-11-2026 | 1,73 m | Sentinel-1 | Usable. No se procesó: el río estaba igual que el 13-11 |
| 25-11-2026 | 2,55 m | Sentinel-1 | Procesada |
| 30-11-2026 | 3,76 m | Sentinel-1 | Procesada. La órbita 141 no cubre el 15 % este de la zona |
| 07-12-2026 | 5,32 m | Sentinel-1 | Procesada |
| 12-12-2026 | 6,38 m | Sentinel-1 | Procesada |
| 13-12-2026 | 6,63 m | Sentinel-2 | Sin nubes |

- Entre el 18-11 y el 11-12-2026 hubo 12 pasadas de Sentinel-2. Todas tienen 70 % de nubes o más en la escena.
- Se abrieron las tres menos nubladas. La del 26-11 (2,82 m) deja ver el 11 % de Asunción. Las del 01-12 y del 03-12 no dejan ver nada, y la de Landsat 9 del 03-12 tampoco.
- Próximas pasadas de Sentinel-1C, si se mantiene el ciclo de 12 días de cada órbita: 19-12 (órbita 68) y 24-12 (órbita 141). [INFERENCIA]

## Qué tan bien ve el radar

Medido con `validacion/medir.py`; resultado en `datos/validacion_radar.csv`. El umbral del radar se fija en cada escena con agua y tierra seguras, sin mirar la foto del día (`validacion/agua_satelite.py`, función `referencias`).

| Radar | Foto óptica | El radar encuentra | La foto le confirma | El radar ve |
|---|---|---|---|---|
| 13-11-2026 | 13-11-2026, mismo día | 89 % del agua de la foto | 90 % de su agua | 24 % de la zona |
| 12-12-2026 | 13-12-2026, un día después y 25 cm más de río | 84 % | 94 % | 23 % de la zona |

- El otro 76 % de la zona es edificado o arbolado según ESA WorldCover 2021. Ahí el radar queda sin dato.
- El 13-12 la foto óptica muestra 20,1 km² de agua en lugares donde el radar no ve.
- Dentro de Asunción el radar no sirve para seguir la crecida ni para probar el modelo. Marca 0,3 a 0,4 km² de agua nueva en todas las fechas, con el río en 2,55 m o en 6,38 m. El 13-11, con el río bajo, ya marcaba 0,39 km² que la foto del mismo día no confirma.

## Copernicus GFM sobre Asunción

- Catálogo: `https://stac.eodc.eu/api/v1/search?collections=GFM&bbox=-57.72,-25.40,-57.50,-25.18`. Devuelve 99 escenas entre el 01-09 y el 15-12-2026.
- Se abrieron las 12 pasadas del 12-11 al 14-12-2026. Cubren la zona las de 13-11, 18-11, 25-11, 30-11, 07-12 y 12-12. Las otras seis son de la misma tesela, pero la franja del radar no llega a Asunción.
- La máscara de exclusión del 12-12-2026 tapa el 72,3 % de la zona. Excluye lo urbano (más de 35 % de probabilidad de edificación en GHSL), la vegetación densa y lo que está 10 m o más sobre el drenaje ([documentación](https://extwiki.eodc.eu/GFM/PDD/GFM_Product_Output_Layers)).
- Comparado con la foto del 13-12-2026: GFM marca 35,2 km² de agua y la foto 61,6 km². De lo que marca GFM, la foto confirma 31,8 km² (90 %).
- Licencia: libre, incluso comercial, con crédito a CEMS ([términos](https://extwiki.eodc.eu/GFM/Terms_and_conditions)).
- Latencia declarada: 8 horas o menos ([resumen técnico](https://extwiki.eodc.eu/en/GFM/PUM/TechnicalOverview)).

## Qué no sirve

| Fuente | Por qué |
|---|---|
| Google Maps y Google Earth | Las imágenes no son en tiempo real ([ayuda de Google Earth](https://support.google.com/earth/answer/6327779)). Los términos prohíben usarlas para crear o ampliar otro conjunto de datos de mapas ([términos](https://www.google.com/help/terms_maps/)) |
| Google Flood Hub | Paraguay figura como país cubierto, pero Google dice que no genera mapas de inundación en zonas urbanas ([ayuda](https://support.google.com/flood-hub/answer/15638004)). Sus mapas son modelos, no observaciones |
| Copernicus EMS Rapid Mapping | No hay activación para Paraguay. La única de la lista es EMSR383, incendios de 2019 ([lista](https://mapping.emergency.copernicus.eu/activations/api/activations/?limit=1100&offset=0)) |
| Carta Internacional Espacio y Grandes Catástrofes | Sin activación para Paraguay en 2026 ([activaciones](https://disasterscharter.org/activations)) |
| Maxar (ahora Vantor) y Planet, datos abiertos de desastres | Ningún evento de Paraguay ([Vantor](https://vantor.com/company/open-data-program/), [Planet](https://www.planet.com/disasterdata/)). Licencia CC BY-NC 4.0 |

Una activación de Copernicus EMS o de la Carta daría imágenes de menos de 1 m y un mapa oficial del agua. Solo la puede pedir un organismo autorizado del país.

## No verificado

- Productos de UNOSAT para Paraguay: la página de productos no cargó.
- Si Google Flood Hub tiene un punto de medición en Asunción.
- La activación EMSR938 de Copernicus: no aparece en la lista pública y su página está vacía.
- NASA OPERA DSWx: se confirmó que hay escenas del 25-11 al 13-12-2026, pero no se bajó ninguna.
- Producto de inundación NASA LANCE (VIIRS, 250 m): no se abrió ninguna tesela.
- Las fechas de las próximas pasadas de Sentinel-1 salen del ciclo de 12 días, no del plan de adquisición de la ESA.
