# Licencia de los datos

- **El código** (los scripts de Python y la página `visor/index.html`) tiene licencia MIT: ver [LICENSE](LICENSE).
- **Los datos** tienen licencia [CC BY-NC-SA 4.0](https://creativecommons.org/licenses/by-nc-sa/4.0/deed.es): se pueden copiar y adaptar citando la fuente, sin fines comerciales y compartiendo lo que se derive con la misma licencia.

Los datos llevan esa licencia porque salen del terreno [FABDEM V1-2](https://data.bris.ac.uk/datasets/s5hqmjcdj8yo2ibzi9b4ew3sn/readme.txt) (Hawker y otros, 2022, Universidad de Bristol), que la exige para todo lo que se derive de él.

## Qué cubre

- `visor/datos/`: la simulación, las fotos satelitales ya procesadas, los lugares del mapa y las marcas de la regla.
- Los archivos CSV de `datos/`: los niveles del río, los lugares informados, las fotos de prensa ubicadas y los resultados de las pruebas.
- `validacion/figuras/`.

## Lo que no es de este proyecto

Conserva la licencia de quien lo hizo. Se cita en la página, en "Cómo se calcula", y en el README, en "Datos usados".

- **Las notas y las fotos de prensa son de cada medio.** Las fotos no están en este repositorio: la página las muestra desde el sitio del medio, con su crédito y el enlace a la nota. De las notas se copia solo la frase que nombra el lugar, textual y con enlace.
- **El nivel del río** lo publica la [Dirección de Meteorología e Hidrología (DMH)](https://www.meteorologia.gov.py/).
- **Las fotos satelitales:** Sentinel-2, del programa Copernicus de la Unión Europea y la ESA (contiene datos modificados de Copernicus Sentinel), y Landsat, del USGS y la NASA.
- **El terreno:** FABDEM is produced using Copernicus WorldDEM-30 © DLR e.V. 2010-2014 and © Airbus Defence and Space GmbH 2014-2018 provided under COPERNICUS by the European Union and ESA; all rights reserved. The organisations in charge of the Copernicus programme by law or by delegation do not incur any liability for any use of the Copernicus WorldDEM-30.
- **La Costanera y el límite de Asunción** salen del "Mapa en capas" de la Municipalidad de Asunción. Ese archivo no está en el repositorio.
- **El mapa de fondo** no está en el repositorio: la página lo carga de [OpenFreeMap](https://openfreemap.org/), con datos de [OpenStreetMap](https://www.openstreetmap.org/copyright).
