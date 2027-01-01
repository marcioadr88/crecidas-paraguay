# Puntos de control: lugares con nombre que el río alcanzó o no alcanzó, con la lectura del hidrómetro de ese día

Armado el 15-12-2026. Los datos están en [`datos/puntos_control.csv`](../datos/puntos_control.csv): 63 puntos, 46 `mojado` y 17 `seco`. PC39 y PC40 se sumaron el 17-12-2026; PC41, el 21-12-2026, PC42 a PC44, el 22-12-2026, PC45 a PC49, el 24-12-2026, PC50 y PC51, el 25-12-2026, PC52 a PC54, el 26-12-2026, PC55 a PC57, el 27-12-2026, PC58 y PC59, el 28-12-2026, PC60, el 30-12-2026, PC61 y PC62, el 31-12-2026, y PC63, el 1-1-2027. Lo que quedó afuera está en [No verificado](#6-no-verificado).

## Empezá por acá

1. Abrí `datos/puntos_control.csv` y compará cada fila con el modelo: el punto debería estar bajo agua si `estado` es `mojado` y seco si es `seco`, con el río en `nivel_m`.
2. Usá primero los puntos fuertes (sección 4): la avenida Stella Maris (se moja entre 6,82 y 7,20 m), las dos esquinas de Santa Ana de 2019 (34 Proyectadas mojada, 32 Proyectadas seca, a 144 m una de otra) y la Costanera seca con 7,88 m.
3. Dejá los nueve puntos de 1983 para el final: son recuerdos o notas de archivo y el terreno cambió desde entonces.

| Crecida | Puntos | Mojado | Seco | Lecturas usadas (DMH) |
|---|---|---|---|---|
| Diciembre 2026 | 38 | 28 | 10 | 5,87 a 9,39 m |
| 2019 | 7 | 5 | 2 | 6,86 a 7,54 m |
| 2015-16 | 7 | 3 | 4 | 6,78, 7,61 y 7,88 m |
| 2014 | 2 | 1 | 1 | 7,20 m |
| 1983 | 9 | 9 | 0 | 9,01 m |
| **Total** | **63** | **46** | **17** | |

---

## 1. Cómo se juntaron los puntos

1. **Fuentes.** Partí de la tabla 3 de [`estudios-inundacion.md`](estudios-inundacion.md) y volví a abrir cada nota con puntos de calle. Después busqué notas del 5 al 15 de diciembre de 2026 (ABC Color, Última Hora, Hoy, RDN, SNT, Monumental, EFE, Municipalidad de Asunción) y de las crecidas de 2019, 2015-16, 2014, 1992 y 1983.
2. **Qué entra.** Un punto entra solo si la fuente tiene fecha, dice que el agua llegó o no llegó a un lugar con nombre, y ese lugar se pudo ubicar en OpenStreetMap. La cita de cada fila está copiada de la fuente y fue comprobada contra la página guardada.
3. **Ubicación.** Bajé de Overpass (`overpass.openstreetmap.fr`) las calles y los lugares con nombre de la zona, con fecha de datos 15-12-2026.
   - Esquina: el nodo que comparten las dos calles.
   - Tramo de calle: tres filas (los dos extremos y el punto medio, calculado sobre la calle).
   - Lugar (club, edificio, plaza): el centro del polígono de OSM.
4. **`incertidumbre_m`.** Es el radio dentro del cual está el lugar que describe la fuente: 30 a 50 m para una esquina, 60 a 200 m para un club o un edificio, 250 m para "parte de la avenida".
5. **Lectura del hidrómetro.** Sale de la página de la DMH (`vermas_convencional.php?code=2000086218`), buscada por fecha. Todas las fechas tienen lectura. Si la nota trae otra cifra, la diferencia está en la sección 3.
6. **`seco` no siempre es textual.** Cinco de los 14 puntos secos son refugios o lugares donde la fuente describe gente alojada o instalaciones sin agua; están marcados en las tablas como "seco (por refugio)" o "seco (por contraste)".

---

## 2. Puntos por crecida

"Cómo se ubicó" da el elemento de OSM. Las citas completas y las coordenadas están en el CSV.

### Diciembre 2026 (en curso)

| id | Lugar | Fecha | Nivel (m) | Estado | ± m | Cómo se ubicó | Fuente |
|---|---|---|---|---|---|---|---|
| PC01 | Stella Maris esq. Díaz de Pefaur (extremo oeste del tramo cerrado) | 15-12-2026 | 7,10 | mojado | 100 | Nodo 1764172961, compartido por las dos calles | [ABC Color](https://www.abc.com.py/nacionales/2026/12/15/video-el-agua-cubre-la-avenida-stella-marys-y-llega-a-las-oficinas-de-gobierno/) |
| PC02 | Stella Maris, punto medio del tramo | 15-12-2026 | 7,10 | mojado | 60 | Punto medio de los 505 m entre PC01 y PC03 | Misma nota |
| PC03 | Stella Maris a la altura de Don Bosco (extremo este) | 15-12-2026 | 7,10 | mojado | 100 | Vértice de Stella Maris más cercano al inicio de "Don Juan Melchor Bosco" (vía 23146718), a 70 m; en OSM las dos calles no se tocan | Misma nota |
| PC04 | Stella Maris frente a las Oficinas de Gobierno | 14-12-2026 | 6,82 | mojado | 150 | Mismo punto que PC02 | [Hoy](https://www.hoy.com.py/nacionales/2026/12/14/nuevas-oficinas-de-gobierno-afectadas-por-la-crecida-del-rio-paraguay) |
| PC05 | Puerto de Asunción, explanada del muelle | 15-12-2026 | 7,10 | seco | 200 | Edificio "Centro Cultural del Puerto de Asunción" (vía 392785336); el muelle no está dibujado en OSM | [ABC Color](https://www.abc.com.py/nacionales/2026/12/15/ante-avance-de-las-aguas-puertos-ya-inicia-su-plan-de-contingencia-y-evacuaciones) |
| PC06 | Centro Comunal Loma San Jerónimo | 15-12-2026 | 7,10 | seco (por refugio) | 30 | Vía 654310020 | [ABC Color](https://www.abc.com.py/nacionales/2026/12/15/video-el-agua-cubre-la-avenida-stella-marys-y-llega-a-las-oficinas-de-gobierno/) |
| PC07 | Club Oriental, estadio (Chacarita) | 15-12-2026 | 7,10 | mojado | 60 | Cancha "Club Oriental" (vía 164815515) | [Monumental](https://www.monumental.com.py/noticias/futbol-a-lo-grande/clubes-de-la-chacarita-en-emergencia-por-la-severa-crecida-del-rio-paraguay) |
| PC08 | Resistencia Sport Club, cancha (Chacarita) | 15-12-2026 | 7,10 | seco (por contraste) | 60 | Cancha "Resistencia Sport Club" (vía 164815285) | Misma nota |
| PC09 | Club Deportivo de Puerto Sajonia, canchas y playa | 13-12-2026 | 6,63 | mojado | 150 | Predio "Club Deportivo Sajonia" (vía 259352004) | [Última Hora](https://www.ultimahora.com/video-rio-paraguay-llega-a-6-63-metros-e-inunda-viviendas-de-sajonia) |
| PC10 | Playa de la Costanera | 13-12-2026 | 6,63 | mojado | 200 | Playa (vía 391398116) | [SNT](https://www.snt.com.py/noticia/la-crecida-del-rio-paraguay-borra-la-playa-de-la-costanera/) |
| PC11 | Turista Róga, Costanera | 13-12-2026 | 6,63 | mojado | 80 | Edificio "Turista Roga" (vía 974845410) | Misma nota |
| PC12 | Refugio del ex Autocine, Costanera Norte | 13-12-2026 | 6,63 | seco (por refugio) | 150 | **No está en OSM.** Coordenada de la planilla de refugios de la Municipalidad (REF-006, "ubicación correcta"), a 135 m de la Costanera José Asunción Flores | [ABC Color](https://www.abc.com.py/nacionales/2026/12/13/el-nino-en-asuncion-municipalidad-suma-93-refugios-y-reporta-casi-30000-desplazados) |
| PC13 | Albergue del R. I. 14 (Tacumbú) | 11-12-2026 | 6,08 | seco (por refugio) | 300 | Edificio "Comandancia 1a DI" (vía 461447741); la planilla municipal (REF-014) lo pone a 300 m | [Municipalidad](https://www.asuncion.gov.py/intendencia/intendenta-recorre-zonas-afectadas-por-la-crecida-y-da-seguimiento-a-la-asistencia-a-las-familias) |
| PC14 | Refugio del predio ex COPACO, junto al Jardín Botánico | 10-12-2026 | 5,87 | seco (por refugio) | 250 | **No está en OSM.** Coordenada de la planilla municipal (REF-005); la Escuela Fray Bartolomé de las Casas de OSM queda a 208 m | [EFE](https://efe.com/medio-ambiente/2026-12-10/crecidas-rio-paraguay-incertidumbre-precariedad) |
| PC40 | Comisaría 24.ª Metropolitana (Bañado Sur) | 17-12-2026 | 7,50 | mojado | 100 | Comisaría "Comisaría 24ta Metropolitana" (amenity=police) | [ABC Color](https://www.abc.com.py/nacionales/2026/12/17/crecida-del-rio-paraguay-policia-patrulla-en-lancha-las-inundadas-calles-del-banado-sur/) |
| PC41 | Av. General Santos y Costanera (acceso a la Costanera Norte, junto al refugio de la Fracción A3) | 20-12-2026 | 8,26 | mojado | 150 | Cruce de la Avenida General Máximo Santos y la Avenida Costanera (nodo 4039118148). La Municipalidad cerró General Santos "en el tramo comprendido entre la avenida Artigas y la Costanera" "debido a la inundación" ([Municipalidad](https://www.asuncion.gov.py/costanera/costanera-ingreso-al-microcentro-por-colon-y-salida-por-rio-ypane)) | [ABC Color](https://www.abc.com.py/nacionales/2026/12/20/rio-paraguay-alcanza-la-costanera-norte-y-analizan-reevacuar-a-familias/) |
| PC42 | Biblioteca y Archivo Central del Congreso Nacional (Río Ypané y Costanera) | 21-12-2026 | 8,50 | mojado | 60 | Nodo "Biblioteca del Congreso Nacional y archivo central" (5413253621). El agua entró al subsuelo y cubrió la calle del costado | [ABC Color](https://www.abc.com.py/espectaculos/cultura/2026/12/21/biblioteca-y-archivo-central-del-congreso-cierra-al-publico-tras-sufrir-el-impacto-de-la-crecida/) |
| PC43 | Centro Comunal Loma San Jerónimo, sobre la calle Agustín Barboza | 22-12-2026 | 8,68 | mojado | 50 | Mismo edificio que PC06 (vía 654310020), que con 7,10 m estaba seco | [Última Hora](https://www.ultimahora.com/el-nino-acorrala-a-damnificados-refugios-en-asuncion-cerca-de-hundirse-por-crecida-del-rio) |
| PC44 | Paseo costero Virgen del Carmen (Villa Elisa) | 22-12-2026 | 8,68 | mojado | 200 | Vía "Paseo costero Virgen del Carmen" (1580745350), fuera de Asunción, a unos 250 m del borde sur del mapa | [Megacadena](https://megacadena.com.py/villa-elisa-clausura-su-paseo-costero-por-tiempo-indefinido-ante-el-avance-del-rio/) |
| PC45 | Asociación Paraguaya de Caza y Pesca (APCP), portón sobre Av. Perón, Itá Enramada | 23-12-2026 | 8,82 | mojado | 150 | **No está en OSM.** Av. Perón 4280, según el [sitio del club](https://apcp.com.py/), y Gua'a Hovy, según un [directorio](https://www.buscoinfo.com.py/local/asociacion-paraguaya-de-caza-y-pesca/LOC837470001) que da la coordenada; la calle Gua'a Hovy de OSM (vía 465288463) pasa a unos 20 m. En la foto el agua sale por el portón hasta la vereda | [ABC Color](https://www.abc.com.py/nacionales/2026/12/23/rio-paraguay-ya-inundo-el-club-de-caza-y-pesca-y-llega-a-la-avenida-peron/) |
| PC46 | Av. Perón a la altura del ingreso al Puerto Itá Enramada | 23-12-2026 | 8,82 | mojado | 150 | Punto donde la avenida entra al predio "Puerto Itá Enramada" (nodo 1734612512). El lugar sale de [ABC Color](https://www.abc.com.py/nacionales/2026/12/23/rio-paraguay-ya-inundo-el-club-de-caza-y-pesca-y-llega-a-la-avenida-peron/): "Cerca del ingreso del Puerto Ita Enramada". El agua cubría una parte de la calzada y los autos pasaban | [Hoy](https://www.hoy.com.py/nacionales/2026/12/23/crecida-del-rio-alcanza-la-avenida-peron-en-ita-enramada) |
| PC47 | Subestación Puerto Botánico de la ANDE | 24-12-2026 | 8,94 | seco | 100 | Subestación "Substatica Jardín Botánico" (vía 30824529). [INFERENCIA] Es la misma: la foto de la nota la muestra al lado del puente Héroes del Chaco. La ANDE calcula que correría riesgo con 11,02 m; el modelo la moja con 10,39 | [ABC Color](https://www.abc.com.py/economia/2026/12/24/a-cuanto-esta-de-inundarse-la-subestacion-puerto-botanico-de-la-ande/) |
| PC48 | Centro Cultural del Puerto de Asunción | 24-12-2026 | 8,94 | mojado | 200 | Mismo edificio que PC05 y PC26, que con 7,10 y 7,88 m estaba seco. Según NPY se inundaron los sectores de abajo | [Telefuturo](https://www.telefuturo.com.py//rio-paraguay-avanza-aceleradamente-y-toma-el-centro-cultural-el-puerto) |
| PC49 | Planta Asfáltica de la Municipalidad (Av. Gral. Santos casi Artigas) | 24-12-2026 | 8,94 | mojado | 150 | Centro del predio municipal de esa avenida (vía 586386073). [INFERENCIA] La planta no tiene nombre en OSM; la dirección es de Última Hora, 16-07-2026 | [Última Hora](https://www.ultimahora.com/crecida-del-rio-paraguay-inunda-el-90-de-la-planta-asfaltica-y-paraliza-la-produccion-de-mezcla-en-asuncion) |
| PC50 | Colón esq. Benjamín Constant | 24-12-2026 | 8,94 | mojado | 50 | Nodo que comparten las dos calles (-25.2767017, -57.6401661), a 50 m de Colón y El Paraguayo Independiente (PC30, 1983). Lo repite [La Nación](http://www.lanacion.com.py/pais/2026/12/24/el-rio-paraguay-iguala-en-asuncion-el-record-historico-de-1983-al-alcanzar-los-901-metros/) el mismo día. Dejándolo afuera, el modelo corregido lo moja con 7,8 m | [Última Hora](https://www.ultimahora.com/impactante-crecida-del-rio-paraguay-iguala-record-historico-de-1983-en-asuncion) |
| PC51 | Av. Stella Maris esq. Hernandarias | 20-12-2026 | 8,26 | seco | 100 | Nodo que comparten las dos calles (-25.2765441, -57.6417203). La nota, del jueves 24-12, dice que "el domingo" el río no había llegado a Hernandarias y que hasta Colón "todo estaba seco". [INFERENCIA] El domingo es el 20-12 y el punto es la esquina con Stella Maris, la avenida de la que habla. Dejándolo afuera, el modelo corregido lo moja con 8,5 m | [Última Hora](https://www.ultimahora.com/impactante-crecida-del-rio-paraguay-iguala-record-historico-de-1983-en-asuncion) |
| PC52 | Damas Argentinas casi Dublín (barrio Tablada Nueva) | 24-12-2026 | 8,94 | mojado | 100 | Primer informe de este barrio. En OpenStreetMap las dos calles no llegan a tocarse: el punto es la mitad de los 100 m que separan la punta de Damas Argentinas (vía 276330125) de Dublín (vía 276330116). [INFERENCIA] «Casi Dublín» es ese extremo. Lo dan también [ABC Color](https://www.abc.com.py/policiales/2026/12/25/victima-fatal-numero-27-del-temporal-en-paraguay-un-cuerpo-floto-en-el-barrio-tablada/) y [ADN Digital](https://www.adndigital.com.py/temporal-deja-otra-victima-hombre-murio-ahogado-en-una-zona-anegada-de-tablada/). La nota es por una muerte: la cita usa solo la parte del lugar | [La Nación](http://www.lanacion.com.py/pais/2026/12/25/un-hombre-de-62-anos-fue-encontrado-sin-vida-en-una-calle-inundada-del-barrio-tablada/) |
| PC53 | Ursicino Velazco esq. Santa Librada (barrio Tacumbú) | 25-12-2026 | 9,01 | mojado | 50 | Nodo que comparten las dos calles (-25.3004504, -57.6637072). Fue a las 2:16; la ANNP había medido 9,02 m a las 21:00 del 24. Lo da también [ABC Color](https://www.abc.com.py/policiales/2026/12/25/sube-a-28-cifra-de-fallecidos-por-el-temporal-ingreso-caminando-a-zona-inundada-y-termino-ahogado/). La nota es por una muerte: la cita usa solo la parte del agua, y la foto, que muestra a la persona, no se usa | [Última Hora](https://www.ultimahora.com/video-salio-de-su-casa-tras-la-cena-de-navidad-y-murio-ahogado-en-la-zona-inundada-en-asuncion) |
| PC54 | Calle Montevideo, entre El Paraguayo Independiente y la Costanera | 25-12-2026 | 9,01 | mojado | 80 | Mitad de ese tramo, que OpenStreetMap llama Río Blanco (vía 446005127). La frase es el pie de la foto F26-22, que muestra el agua de lado a lado y la Costanera seca detrás. [INFERENCIA] La fecha sale del nombre del archivo de la foto | [Última Hora](https://www.ultimahora.com/el-rio-paraguay-avanza-otros-seis-centimetros-y-llega-los-9-09-metros-en-asuncion) |
| PC55 | Calle San Estanislao casi la Costanera (acceso al Club Mbiguá, barrio Tablada Nueva) | 26-12-2026 | 9,09 | mojado | 200 | El acceso que une la Costanera Doctora Serafina Dávalos con San Estanislao; en OpenStreetMap ese tramo se llama Camino Club Mbigua (vía 662217365). El punto está a unos 110 m de la Costanera. El agua estaba «a aproximadamente un metro de la avenida Costanera». Lo da también [Última Hora](https://www.ultimahora.com/buscan-a-adolescente-desaparecido-en-una-zona-inundada-de-la-costanera-norte-de-asuncion). Las notas son por la búsqueda de un menor: la cita usa solo la parte del lugar, y la foto no se usa | [ABC Color](https://www.abc.com.py/policiales/2026/12/26/asuncion-buscan-a-menor-que-desaparecio-mientras-se-banaba-en-una-zona-inundada/) |
| PC56 | Teniente Prats esq. Coronel Lirio (Sajonia) | 26-12-2026 | 9,09 | mojado | 80 | Nodo que comparten las dos calles (-25.2964165, -57.6666223). De ahí salen paseos en canoa por Teniente Prats. [INFERENCIA] La esquina es el embarcadero: el agua llega ahí, no se sabe si la cubre. La fecha es la de la nota; los paseos ya estaban el [25-12](https://www.ultimahora.com/bautizan-como-la-nueva-venecia-a-calle-inundada-de-sajonia-donde-hasta-ofrecen-paseos-en-canoa) | [La Nación](http://www.lanacion.com.py/lnpop/2026/12/26/el-paraguayo-no-se-rinde-chapuzones-y-asado-marino-para-sobrellevar-las-inundaciones/) |
| PC57 | Complejo Veranda del Yacht y Golf Club (Lambaré) | 26-12-2026 | 9,09 | mojado | 60 | **No está en OSM.** [INFERENCIA] Se ubicó en la imagen satelital de Esri por su forma, igual a la de la foto F26-23: frente curvo, ala recta y pileta de tres lóbulos. ABC Color lo da en [Av. del Yacht y Golf Club 90](https://www.abc.com.py/edicion-impresa/suplementos/gastronomia/la-musique-del-yacht-1704180.html) | [Última Hora](https://www.ultimahora.com/ita-enramada-es-la-primera-vez-que-vivo-esta-experiencia-el-agua-nunca-llego-hasta-la-calle) |
| PC58 | Refugio de la Cancha Siembra (Cateura, Bañado Sur) | 27-12-2026 | 9,17 | mojado | 100 | Coordenada de la planilla de refugios de la Municipalidad, a unos 50 m de una cancha sin nombre de OSM (vía 804525431). Lo dijo una autoridad municipal: «refugios tomados por las aguas». La cita une el principio de la frase con el tramo de este lugar. Dejándolo afuera, el modelo acierta en el punto | [Última Hora](https://www.ultimahora.com/asuncion-crecida-del-rio-no-para-y-buscan-nuevos-predios-para-reubicar-a-mas-familias) |
| PC59 | Refugio del predio Benito Roggio (Cañadón Chaqueño, zona Botánico) | 27-12-2026 | 9,17 | mojado | 150 | Coordenada de la planilla de refugios de la Municipalidad, a unos 50 m del nodo 9755471020 de OSM. No se sabe qué parte del predio tiene agua. Sale de la misma frase que PC58. Dejándolo afuera, el modelo acierta en el punto | [Última Hora](https://www.ultimahora.com/asuncion-crecida-del-rio-no-para-y-buscan-nuevos-predios-para-reubicar-a-mas-familias) |
| PC60 | Escuela Elisa Alicia Lynch (Chacarita, barrio Ricardo Brugada) | 29-12-2026 | 9,29 | mojado | 50 | Centro del edificio en OSM (vía 923389319). La frase es el pie de la foto F26-24, que muestra el patio con agua casi hasta los techos. [INFERENCIA] La fecha es la de la nota. La misma escuela está en la foto F16-09, de 2016. Dejándolo afuera, el modelo acierta en el punto | [ABC Color](https://www.abc.com.py/nacionales/2026/12/29/mec-el-mapa-de-las-113-escuelas-inundadas-y-donde-estan-ubicadas/) |
| PC61 | Predio del Gran Hospital de Asunción (relleno de la zona Capitán Bozzano, entre Sajonia y Tacumbú) | 30-12-2026 | 9,33 | seco | 100 | Centro del arenal que se ve en la imagen satelital de Esri. Es el que Última Hora marca con un círculo en el mapa de esa nota, calzado con tres rotondas de la Costanera Sur. Lo dice el ministro de Obras Públicas, que aclara que las calles de alrededor están inundadas. Una médica del sindicato había publicado que el terreno estaba «bajo agua». Dejándolo afuera, el modelo falla por 510 m: es un relleno de 2017 a 2019, que el mapa de alturas no tiene | [Última Hora](https://www.ultimahora.com/crecida-del-rio-amenaza-al-gran-hospital-de-asuncion-y-mopc-no-descarta-elevar-la-cota) |
| PC62 | Unidad de Salud de la Familia de Camsat (Bañado Tacumbú) | 30-12-2026 | 9,33 | mojado | 100 | Camsat no está en OSM: se ubicó con el mapa de Google que muestra la nota de PC61, calzado con tres rotondas de la Costanera Sur. La frase es el pie de la foto F26-25. [INFERENCIA] La fecha es la de la nota. Dejándolo afuera, el modelo acierta en el punto | [Última Hora](https://www.ultimahora.com/ya-son-42-las-unidades-de-salud-de-la-familia-reubicadas-por-inundaciones) |
| PC63 | Tambores con pilas junto a la Fundación Itá Enramada, Paseo del Yacht y Lapacho Amarillo (Lambaré) | 31-12-2026 | 9,39 | seco | 100 | Esquina de Paseo del Yacht y Golf Club y Lapacho Amarillo en OSM (nodo común). La esquina de la fundación la da [ABC Color](https://www.abc.com.py/nacionales/fiscalia-intima-a-dos-municipalidades-1291872.html) en una nota anterior; [Última Hora](https://www.ultimahora.com/lambare-verifican-tambores-con-pilas-ante-posibilidad-de-dano-ambiental) aclara que los tambores están en la calle, fuera del predio, y nombra un puente, que en OSM está al lado de la esquina. Según [ABC Color](https://www.abc.com.py/nacionales/2026/12/31/fiscalia-y-mades-intervienen-por-tambores-con-pilas-a-metros-de-la-inundacion-en-lambare/), a menos de 10 metros del río. Dejándolo afuera, el modelo acierta en el punto | [Hoy](https://www.hoy.com.py/nacionales/2026/12/31/a-18-centimetros-del-agua-fiscalia-interviene-por-tambores-con-pilas-en-lambare) |

### 2019

| id | Lugar | Fecha | Nivel (m) | Estado | ± m | Cómo se ubicó | Fuente |
|---|---|---|---|---|---|---|---|
| PC15 | 34 Proyectadas esq. Antequera (Santa Ana) | 01-06-2019 | 7,53 | mojado | 30 | Nodo 1443141235 | [Última Hora](https://www.ultimahora.com/continua-subida-del-rio-paraguay-trae-nuevo-fantasmas-1983-n2823054) |
| PC16 | 32 Proyectadas esq. Antequera (Santa Ana) | 01-06-2019 | 7,53 | seco | 30 | Nodo 1443140805 | Misma nota |
| PC17 | Bartolomé Coronel esq. Tte. Kanonnikoff, ex De la Residenta (Varadero) | 01-06-2019 | 7,53 | seco | 40 | Nodo 250037955 | Misma nota |
| PC18 | Stella Maris, punto medio del tramo | 01-06-2019 | 7,53 | mojado | 250 | Mismo punto que PC02 | Misma nota |
| PC19 | Club Deportivo de Puerto Sajonia, portones | 26-05-2019 | 7,54 | mojado | 100 | Vértice de "Capitán José Bozzano" (vía 28273092) más cercano al predio del club | [ADN Digital](https://www.adndigital.com.py/asuncion-al-borde-del-desastre-y-en-pilar-el-rio-sigue-avanzando/) |
| PC20 | Escuela Caacupemí de Fe y Alegría (Bañado Norte) | 15-04-2019 | 6,95 | mojado | 40 | Edificio de la escuela (vía 916814106) | [El País](https://elpais.com/internacional/2019/04/15/america/1555353336_925522.html) |
| PC21 | Stella Maris, punto medio del tramo | 16-06-2019 | 6,86 | mojado | 250 | Mismo punto que PC02 | [Última Hora](https://www.ultimahora.com/mopc-contratista-del-metrobus-elevara-la-avda-stella-maris-n2826121) |

### 2015-16

| id | Lugar | Fecha | Nivel (m) | Estado | ± m | Cómo se ubicó | Fuente |
|---|---|---|---|---|---|---|---|
| PC22 | Club Deportivo de Puerto Sajonia | 22-12-2015 | 7,61 | mojado | 150 | Predio del club (vía 259352004) | [Última Hora](https://www.ultimahora.com/la-crecida-del-rio-alcanza-761-m-asuncion-la-peor-riada-2000-n954058) |
| PC23 | Costanera José Asunción Flores, extremo oeste (Colón) | 30-12-2015 | 7,88 | seco | 50 | Nodo 5053744036 | [ABC Color](https://www.abc.com.py/edicion-impresa/locales/las-aguas-amenazan-con-inundar-el-puerto-y-la-costanera-de-asuncion-1440512.html) |
| PC24 | Costanera, punto medio del tramo Colón - Gral. Santos | 30-12-2015 | 7,88 | seco | 50 | Vértice de la calzada a mitad de camino (1,4 km de cada extremo) | Misma nota |
| PC25 | Costanera, extremo este (Av. Gral. Santos) | 30-12-2015 | 7,88 | seco | 50 | Vértice donde la Costanera se une con Av. Gral. Máximo Santos | Misma nota |
| PC26 | Puerto de Asunción | 30-12-2015 | 7,88 | seco | 200 | Mismo edificio que PC05 | Misma nota |
| PC27 | Playa de la Costanera | 30-12-2015 | 7,88 | mojado | 200 | Playa (vía 391398116) | Misma nota |

### 2014

| id | Lugar | Fecha | Nivel (m) | Estado | ± m | Cómo se ubicó | Fuente |
|---|---|---|---|---|---|---|---|
| PC28 | Stella Maris, punto medio del tramo | 02-07-2014 | 7,20 | mojado | 250 | Mismo punto que PC02 | [AFP en BioBioChile](https://www.biobiochile.cl/noticias/2014/07/02/16-mil-familias-de-paraguay-fueron-evacuadas-por-crecida-de-rio-que-inundo-calles-de-asuncion.shtml) |
| PC29 | Av. Colón cerca del puerto (esq. El Paraguayo Independiente) | 02-07-2014 | 7,20 | seco | 100 | Nodo 5053744036 | Misma nota |

### 1983 (récord, 9,01 m)

Todas las filas llevan la fecha y la lectura del pico (29-05-1983). Ninguna fuente dice qué día se vio el agua en cada lugar.

| id | Lugar | Estado | ± m | Cómo se ubicó | Tipo de fuente | Fuente |
|---|---|---|---|---|---|---|
| PC30 | Colón esq. El Paraguayo Independiente | mojado | 30 | Nodo 5053744036 | Archivo del diario | [ABC Color, 22-10-2026](https://www.abc.com.py/nacionales/2026/10/22/video-asi-fue-la-historica-crecida-de-1983/) |
| PC31 | Palacio de López, fachada hacia el río | mojado | 80 | Edificio (vía 957263953) | Archivo del diario | Misma nota |
| PC32 | Aduana del Puerto | mojado | 100 | Edificio "Dirección Nacional de Aduanas - Potestad Aduanera" (vía 459250631) | Archivo del diario | Misma nota |
| PC33 | Plaza Isabel la Católica ("plazoleta frente al Puerto") | mojado | 60 | Plaza (vía 391398110) | Recuerdo de un meteorólogo | [RDN, 15-12-2026](https://www.rdn.com.py/2026/12/15/la-crecida-del-rio-paraguay-y-la-inundacion-de-1983) |
| PC34 | Presidente Franco esq. Colón | mojado | 50 | Nodo compartido por "Cristobal Colón" y "Presidente Manuel Franco" | Recuerdo de vecinos | [Última Hora, 1-06-2019](https://www.ultimahora.com/continua-subida-del-rio-paraguay-trae-nuevo-fantasmas-1983-n2823054) |
| PC35 | 32 Proyectadas esq. Antequera (Santa Ana) | mojado | 40 | Nodo 1443140805 | Recuerdo de vecinos | Misma nota |
| PC36 | Bartolomé Coronel esq. Tte. Kanonnikoff, ex De la Residenta (Varadero) | mojado | 40 | Nodo 250037955 | Recuerdo de vecinos | Misma nota |
| PC37 | Club Deportivo de Puerto Sajonia, cancha | mojado | 150 | Predio del club (vía 259352004) | Recuerdo de un historiador | [MSPBS](https://www.mspbs.gov.py/dependencias/portal/adjunto/ae9496-GrandesInundacionesenelParaguay.pdf) |
| PC38 | Club Mbiguá, punta del Banco San Miguel | mojado | 150 | Centro deportivo **sin nombre** en OSM (vía 278153253), al final del "Camino Club Mbigua" | Nota que cita archivos de prensa | [El Parámetro, 15-12-2026](https://elparametro.com/a-43-anos-de-su-mayor-crecida-el-rio-paraguay-vuelve-a-inundar-asuncion) |
| PC39 | Alrededores del Club Deportivo Sajonia, junto al Bañado Tacumbú | mojado | 200 | Coordenada del predio del club (Nominatim) | Nota del día | [Última Hora, 13-12-2015](https://www.ultimahora.com/la-inundacion-ya-llega-las-calles-del-barrio-sajonia-n951960) |

---

## 3. Lectura de la DMH contra la cifra de la nota

| Punto | Fecha | DMH | La nota dice | Diferencia |
|---|---|---|---|---|
| PC14 | 10-12-2026 | 5,87 | EFE: "5,82 metros" | 5 cm |
| PC15 a PC18 | 01-06-2019 | 7,53 | Última Hora: "7,54" (la DMH dio 7,54 el 26-05 y 7,56 el 27-05) | 1 cm |
| PC10 y PC11 | 13-12-2026 | 6,63 | SNT: "amaneció en torno a los 6,38" y luego 6,63 (6,38 es la lectura del 12-12) | Ninguna con la lectura del día |
| Los demás | | | Coinciden o la nota no da cifra (PC07, PC08, PC20, PC21) | 0 |

Otras cifras de prensa que no coinciden con la DMH, en notas que no dieron puntos:

- ABC Color del 5-12-2026 (Club Sajonia) da 4,75 m; la DMH tiene 4,75 el 4-12 y 4,94 el 5-12.
- ABC Color del 10-12-2026 da 5,73 m; la DMH tiene 5,73 el 9-12 y 5,87 el 10-12.
- ABC Color del 23-12-2015 da 7,60 m; la DMH tiene 7,68 ese día.
- Última Hora del 26-12-2015 da 7,82 m "ayer por la tarde"; la DMH tiene 7,80 el 25-12.
- El presidente de la ANNP dijo el 15-12-2026 que en 2019 el río llegó a 7,80 m; la lectura más alta de 2019 que vi en la DMH es 7,58 m (29-05-2019).
- La tesis de Pereira pone 7,88 m el 29-12-2015; la DMH tiene 7,86 ese día y 7,88 el 30 y el 31.

---

## 4. Qué puntos son fuertes y cuáles débiles

**Fuertes (fecha del día, lugar exacto, afirmación directa):**

1. PC02 y PC04, Stella Maris frente a las Oficinas de Gobierno: mojada con 6,82 y 7,10 m. PC21 y PC28 dicen lo mismo en 2019 (6,86) y 2014 (7,20).
2. PC15 y PC16, Santa Ana: el agua cruzaba 34 Proyectadas y le faltaba una cuadra y media para 32 Proyectadas, con 7,53 m. Las dos esquinas están a 144 m.
3. PC23 a PC25, Costanera José Asunción Flores: seca con 7,88 m. Sirve para ver si el modelo de elevación tiene el relleno.
4. PC09 y PC22, Club Deportivo Sajonia: mojado con 6,63 m (2026) y con 7,61 m (2015).
5. PC29 y PC30, la misma esquina de Colón: seca con 7,20 m (2014) y mojada con 9,01 m (1983).

**Débiles, en orden de más a menos débil:**

1. **Recuerdos de 1983 (PC33 a PC37).** Son relatos hechos 36 a 43 años después. Tres fuentes no coinciden sobre hasta dónde subió el agua por Colón: El Paraguayo Independiente (archivo de ABC), Presidente Franco (vecinos, una cuadra más arriba) y Palma (AFP, dos cuadras más arriba, sin esquina; quedó afuera).
2. **PC38, Club Mbiguá.** El polígono de OSM no tiene nombre; lo identifiqué por estar al final del camino que lleva el nombre del club.
3. **PC12 y PC14, refugios ubicados con la coordenada de la Municipalidad.** No están en OSM. Además "seco" sale de que hay familias alojadas, no de una frase.
4. **PC08, Resistencia Sport Club.** La nota dice que está "ligeramente más elevado" y que sus daños son del temporal; no dice "no se inundó".
5. **PC19, portones del Club Sajonia.** La nota del 27-05-2019 dice "hace unos días"; puse la fecha del 26-05. Entre el 19 y el 27 de mayo la DMH marcó de 7,25 a 7,56 m.
6. **PC20, Escuela Caacupemí.** La fecha es la de publicación (15-04-2019); la nota no dice qué día fue el periodista.
7. **PC21, Stella Maris "inundada de cloaca".** El agua era del arroyo Jaén y de cloaca retenidos por el río, no agua del río a la vista.
8. **PC01 y PC03, extremos del tramo cerrado de Stella Maris.** La Municipalidad cerró el tránsito entre esas dos esquinas; el cierre puede empezar antes de donde empieza el agua. En 2019 el MOPC dijo que lo que se inunda es "el medio".
9. **PC05 y PC26, Puerto.** El muelle no está en OSM; el punto es el edificio de entrada, a unos 40 m de la plaza.
10. **PC22, Club Sajonia en 2015.** El 40 % estaba inundado y el resto se mantenía seco con motobombas, aunque el presidente del club dijo que estaban "1,70 metros por debajo del nivel del río" ([ABC Color, 23-12-2015](https://www.abc.com.py/nacionales/el-cdps-a-30-cm-del-cierre-1438553.html)).

**Dos advertencias que valen para varios puntos:**

- PC02 (mojado) y PC06 (seco) están a unos 40 m: caen en píxeles de 30 m vecinos.
- El terreno de 1983 no es el de hoy: la Costanera, sus rellenos y la zona del puerto se construyeron después.

---

## 5. Lo que encontré de paso

- **La Municipalidad publica una planilla de 95 refugios con coordenadas** en `https://emergencia.asuncion.gov.py/api/refugios` (CSV). Trae familias por día del 11 al 15-12-2026 y notas como "posiblemente afectada por la inundación" (Plaza 37, Parroquia Cristo Solidario) o "podría inundarse" (Seccional 45). Solo usé dos coordenadas (PC12 y PC14).
- **OSM tiene polígonos de crecidas pasadas** dibujados por colaboradores: "Sajonia area pantanosa crecida 2015-2016", "Botanico area pantano -- crecida 2015-2016", "jukyty area pantanosa crecida 2015-2016" y "Botanico Norte area pantanosa crecida 2019". No los usé: no dicen con qué imagen ni con qué nivel se trazaron.
- **Cotas dichas por responsables:** muelle del Puerto de Asunción a 8,50 m del hidrómetro (ANNP, 15-12-2026); la avenida Stella Maris debía elevarse a cota 64,5 (MOPC, 16-06-2019); el dique de la pileta de lixiviados de Cateura a 10 m del hidrómetro, subido después a 11 m (Empo, [2015](https://www.hoy.com.py/nacionales/ambientalistas-alertan-sobre-cateura-seam-dice-que-no-hay-peligro-de-catstr) y [2018](https://www.hoy.com.py/nacionales/aclaran-que-rio-debe-llegar-a-los-11-metros-para-que-haya-peligro-en-cateur)).

---

## 6. No verificado

Cada ítem tiene fuente con fecha pero le falta algo para entrar al CSV.

**Diciembre 2026**

- **Bañado Tacumbú, "avenida principal" cubierta** (Última Hora, 11-12-2026, 6,08 m): la nota no nombra la avenida.
- **Club 3 de Febrero de Ricardo Brugada, cancha bajo agua** (Monumental, 15-12-2026): el club no está en OSM.
- **Ex terminal portuaria de Sajonia, "ya está inundada"** y **puesto 5 del puerto clausurado** (ABC Color, 15-12-2026): no los encontré en OSM.
- **Sector Yukyty en Cerro Guy** (ABC Color, 5 y 10-12-2026): la nota da la lectura de Itá Enramada (5,13 m), no la de Asunción, y no nombra calles.
- **Barrio Caacupemí de Mariano Roque Alonso, cerca del puerto Fénix** (La Nación, 5-12-2026): la nota atribuye el agua al "último temporal"; el puerto Fénix no está en OSM.
- **Club Sajonia, parrillas y estacionamiento cerrados** (ABC Color, 5-12-2026): el cierre fue "preventivo"; no dice que hubiera agua.
- **Iglesia de San Felipe (Chacarita) "a punto de ser alcanzada"** (Última Hora, 13-12-2026): la iglesia no tiene nombre en la nota.
- **Refugios de la planilla municipal sin fecha de ocupación:** Plaza 37, Parroquia Cristo Solidario, Seccional 45 y Parque Lineal. No están en OSM con ese nombre.
- **Costanera Sur, barrio San Francisco, Zeballos Cué, Tablada, Puerto Botánico, Banco San Miguel, Lambaré:** las notas de diciembre de 2026 solo los listan como zonas afectadas, sin un lugar con nombre. No encontré ninguna que diga que la Costanera Norte o la Sur estén secas o alcanzadas.
- **Albergue de Costanera y General Santos** (La Nación, 5-12-2026): lo vi citado en un informe de Desastres Anunciados; no abrí la nota.

**2019**

- **Villa Cangrejo (Sajonia), inundada al ceder un muro vecinal** (Hoy, 14-04-2019, 6,92 m): no está en OSM ni en Nominatim.
- **Refugio de la zona Azteca de Puerto Botánico, "a 2 metros del agua"** (Municipalidad, 7-06-2019, 7,30 m): no lo encontré en OSM.
- **Refugios alcanzados por el agua con 7,20 m:** La Piedad, Maracana'i, CAPASA, Arenera, San Blas y Yukyty (Municipalidad, 17-05-2019): los nombres coinciden con varios lugares de OSM o con ninguno.
- **"Un conocido club del barrio" Sajonia bajo agua** (NPY, 10-04-2019, 6,75 m): la nota no lo nombra.

**2015-16**

- **Acceso al Club Sajonia sobre Tte. Bozzano** (Última Hora, 22-12-2015): la nota describe bolsas de arena en el acceso, no dice si el agua cubría la calle. En OSM la calle se llama "Capitán José Bozzano".
- **Av. Juan Domingo Perón, "a medio metro" del río en Itá Enramada** (ABC Color, 30-12-2015): en OSM la avenida recorre más de 2 km dentro del barrio y la nota no dice en qué tramo.
- **Av. Artigas, "a solo un metro" del río** (misma nota): la nota no dice en qué tramo de la avenida.
- **Pileta de lixiviados de Cateura, sin afectación con 7,88 m** (Hoy, 1-02-2018): la pileta no está dibujada en OSM, solo el relleno.

**2014**

- **Club Mbiguá** (ABC Color, 3-07-2014, 7,24 m): es una galería de fotos sin texto; el título dice "afecta".
- **Av. San Estanislao y Pasillo San Agustín, camino al Mbiguá** (ABC Color, 2-06-2014, 5,42 m): el pasillo no está en OSM.
- **Escuelas Santa Cruz, Caacupemí y San Cayetano de Fe y Alegría** (UNICEF, 2014): la página dio error 403.

**1992 y antes**

- **1992 (8,55 m):** no encontré ninguna calle ni lugar alcanzado.
- **Calle Palma en 1983** (AFP, 2014 y 2015): sin esquina.
- **Calle Garibaldi y "las inmediaciones de La Recova" en 1983** (El Parámetro, 15-12-2026): La Recova no está en OSM como lugar y la nota no da esquina.
- **Banco San Miguel cubierto por completo en 1983** (MGAS del MOPC): no volví a abrir el PDF.
- **Calle Montevideo en 1909** (MSPBS): no hay lectura del hidrómetro para esa crecida.

**Fuentes de la tabla 3 que no volví a abrir** porque no traen lugares con nombre: boletín de la DMH de junio de 2019, tesis de Pereira, Boletín n.º 8 de la Municipalidad (2019) y el MGAS.

---

**Próximo paso (2 minutos):** corré el modelo con 7,10 m y mirá PC02 (Stella Maris, tiene que dar agua) y PC12 (ex Autocine, tiene que dar seco). Si falla alguno de los dos, el problema es la elevación de la zona del puerto o el relleno de la Costanera.
