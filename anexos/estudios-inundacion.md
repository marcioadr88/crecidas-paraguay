# Estudios, cotas de defensa y crecidas observadas en Asunción — para validar "el agua llega a X con el hidrómetro en Y"

Investigación web hecha el 15-12-2026. Cada dato lleva su fuente al lado. Lo que no pude confirmar está en [No verificado](#6-no-verificado).

## Empezá por acá

1. **Convertí el hidrómetro a cota:** `cota (msnm) = 54,04 + lectura del hidrómetro`. El cero de la regla del Puerto de Asunción está en 54,04 msnm ([CEMIT-UNA, 2024](https://cemit.una.py/verificaron-valor-de-la-cota-cero-del-rio-paraguay)).
2. **Validá contra las 21 fechas de la tesis de Pereira (UCA, 2020):** trae fecha de imagen Landsat 8 + lectura del hidrómetro de ese día, de 1,70 m a 7,88 m ([tesis, Tabla 2](https://www.conacyt.gov.py/sites/default/files/Tesis_Ricardo_Pereira.pdf)). Es el único material encontrado que ya empareja "nivel del río" con "mancha de agua vista por satélite".
3. **Validá el techo contra 1983 (9,01 m):** hay cinco puntos con nombre de calle (tabla 3).
4. **Tené en cuenta los rellenos a cota 64:** Costanera Norte, Costanera Sur y sus rellenos son posteriores a 2010. Un modelo de elevación viejo no los tiene, y las crecidas de 1983 y 1992 ocurrieron sin ellos.

| Hidrómetro | Cota (cálculo propio: 54,04 + lectura) | Referencia |
|---|---|---|
| 7,00 m | 61,04 msnm | Entre T=5 (60,5) y T=10 (61,2), según tablas de abajo |
| 7,10 m (15-12-2026) | 61,14 msnm | Nivel de hoy según [DMH](https://www.meteorologia.gov.py/nivel-rio/indexconvencional.php) |
| 8,00 m | 62,04 msnm | Cerca de T=25 (61,9–62,0) |
| 9,01 m (récord, 29-05-1983) | 63,05 msnm | Récord según [DMH](https://www.meteorologia.gov.py/nivel-rio/indexconvencional.php); el MGAS del MOPC da la misma cota 63,05 ([MGAS, pág. de línea de base](https://documents1.worldbank.org/curated/en/099041924182530451/pdf/P1753201fddac30d918ef01dcfda72a39a5.pdf)) |

---

## 1. Estudios y mapas oficiales

| # | Estudio | Datos de elevación usados | Método | Niveles o cotas que mapeó | ¿Capas descargables? |
|---|---|---|---|---|---|
| 1 | **BID / IHCantabria, "Riesgo de inundación en Bañados de Asunción" (IDB-TN-2494, abril 2023)** — [PDF](https://publications.iadb.org/publications/spanish/document/Riesgo-de-inundacion-en-banados-de-Asuncion-efectos-del-cambio-climatico.pdf). El informe técnico de base es el del MOPC, programa PR-T1243 — [PDF](https://prvtacumbu.mopc.gov.py/static/pdf/componente2/InformeRiesgos.pdf) | MDT propio de **1 m** que combina: fotogrametría aérea de los dos bañados (**0,3 m**), curvas de nivel 2012 de Nippon Koei (1 m), batimetría del río + cartas Navionics, y ALOS (JAXA) de **12,5 m** para el resto. Incluye a mano los rellenos nuevos "a la cota 64" (BID, sección 3.3) | Modelo hidráulico **InfoWorks ICM** (Innovyze), calibrado con los niveles del Puerto de Asunción. Tramo Villa Hayes–Villeta, 65 km, 660 km² (informe MOPC, sección 2.1) | Mapas de calado para **T=10 y T=100 años**. Niveles por período de retorno (GEV, cero = 54,04): T2 **59,18** · T5 **60,51** · T10 **61,21** · T25 **61,93** · T50 **62,37** · T100 **62,74** · T500 **63,39** msnm (BID, Tabla 4) | **No.** Solo figuras dentro del PDF; no encontré enlace a capas |
| 2 | **MOPC, "Estudios complementarios hidrológicos e hidráulicos del Bañado Sur – Barrio Tacumbú", Producto V (agosto 2020)** — [PDF](https://prvtacumbu.mopc.gov.py/static/pdf/componente2/Analisishidraulico.pdf) | Modelo de elevación de dron con **7 cm** por píxel + batimetría ADCP de la laguna Yrupé | **HEC-RAS 2D**, malla de 10×10 m; caudales de lluvia con SWMM. El nivel del río es la condición de borde | Escenarios con el río en cota +59,67 y por debajo de +58,00. Niveles por período de retorno (distribución Normal): T2 59,23 · T5 60,50 · T10 61,16 · T25 61,87 · T50 62,33 · T100 62,74 · T150 63,00 · T500 63,57 msnm (Tabla 5). Mapas en el Anexo e | **No.** Mapas dentro del PDF |
| 3 | **Tesis de maestría, R. Pereira (UCA, 2020), alerta temprana en barrio Jukyty (Bañado Sur)** — [PDF](https://www.conacyt.gov.py/sites/default/files/Tesis_Ricardo_Pereira.pdf) | **SRTM Plus V3, 30 m** (curvas cada 1 m entre cotas 54 y 64) + **Landsat 8, 30 m** (índice de agua NDWI) | Contorno del agua visto en 21 imágenes Landsat, cada una emparejada con la lectura del hidrómetro de ese día. Usa cero = 54,05 | Zonas inundadas por tramos de 0,5 m, de 4,00 m a más de 7,50 m. Viviendas alcanzadas: 4 m → 26 · 5 m → 179 · 6 m → 636 · 7 m → 1.253 · 7,5 m → 1.373 (Tabla 6, acumulado) | **No.** Pero la lista de fechas y niveles (Tabla 2) se puede reutilizar con Landsat gratis |
| 4 | **Banco Mundial / Deltares, "Sistema de apoyo a la toma de decisiones… PMFC" (agosto 2020)** — [PDF](https://documents1.worldbank.org/curated/en/626331603964881341/pdf/Sistema-de-Apoyo-a-la-Toma-de-Decisions-para-la-Reducci%C3%B3n-del-Riesgo-de-Inundaci%C3%B3n-en-el-Marco-del-Plan-Maestro-de-la-Franja-Costera-PMFC-de-Asunci%C3%B3n.pdf) | Elevación de cada sitio "derivada de floodmap.net" (sección 4.4) | Planilla Excel de profundidad de equilibrio; **no** es un modelo 2D (sección 4.2) | Tabla 4.4 (tomada de ABT-97): T2,33 59,48 · T5 60,59 · T10 61,29 · T25 62,03 · T50 62,51 · T100 62,94 · T500 **63,81** · T1000 **64,13** msnm, con caudales (T500 ≈ 14.009 m³/s) | **No** |
| 5 | **PNUD / SEN, "Atlas de Riesgos de Inundaciones del Área Metropolitana de Asunción" (2020)** — [PDF](https://arquitectos.com.py/uploads/2024/04/Mapas_de_Riesgos_Area_Metropolitana_2020-AMA-y-asuncion.pdf) (copia alojada por un tercero) | No lo dice | Riesgo = amenaza × vulnerabilidad, en 4 clases (bajo a muy alto). La amenaza fluvial cruza "niveles hidrométricos, sus tiempos de recurrencia y la población expuesta" | No da cotas. Mapas a escala 1:200.000 para Asunción, Lambaré, Mariano R. Alonso, Limpio, Luque, San Antonio y Villa Elisa | **No.** Solo PDF |
| 6 | **Tesis de grado, D. Insfrán (FACEN-UNA, 2019), "Zonas vulnerables de inundación en el Bañado Sur"** — [PDF](https://www.geologiadelparaguay.com.py/BanhadoSurDianaInsfran.pdf) | Perfiles de elevación de **Google Earth**; GPS Garmin de mano; QGIS 3.8 | Descriptivo (encuesta + mapa altimétrico). Sin modelo | "El rango de vulnerabilidad se encuentra entre las cotas 60 y 70 m". Barrios más vulnerables: Jukyty, Sajonia, San Cayetano, Santa Ana, Tacumbú | **No** |
| 7 | **TFG FIUNA, Osorio y Genes (2018), "Vinculación de la regla hidrométrica del Puerto de Asunción con áreas en riesgo… Bañado Sur"** — [nota de la FIUNA](https://www.ing.una.py/FIUNA3?p=34207) | No lo dice la nota | Vincula cotas del terreno con la regla del puerto → mapas de área y población en riesgo | "Bajo la cota 64,00 m todas las áreas se reconocen como inundables". Crecidas: 1983 → cota 63,01; 1992 → 62,00; 2016 → 61,00 | **No.** Solo encontré la nota; el trabajo completo no está en línea |
| 8 | **SciELO, Aseretto, Báez y Echeverría (2022)** — [artículo](https://scielo.iics.una.py/scielo.php?pid=S2709-08172022000200016&script=sci_arttext) | SRTM 1 Arc-Second Global (el artículo escribe "1 segundo de arco (90 metros)") | Modelo hidrológico **MGB-IPH** de la cuenca media (caudales), propagación inercial | **Ninguna mancha de inundación.** Estudia caudales en Asunción 1984–2019 y el efecto de la deforestación | **No** |
| 9 | **CNR – CMMAH, "Modelo hidrodinámico del río Paraguay" (2005)** — [PDF](https://geologiadelparaguay.com.py/Modelo-Hidrodinamico-del-rio-Paraguay.pdf) | Perfiles transversales del cauce, uno cada ~10 km; planicie de inundación desde fotogrametría a escala **1:50.000** | Software **CRUE** (1D, ecuaciones de Saint-Venant). Tramo río Apa–Asunción; el nivel en el Puerto de Asunción es condición de borde | Sirve para pronosticar niveles, no mapea la ciudad | **No** |
| 10 | **Cruz Roja Paraguaya / IFRC, mapa "Zonas de riesgo a inundaciones en Asunción. Cotas 64 e inferiores" (4-08-2014)** — [ReliefWeb](https://reliefweb.int/map/paraguay/inundaciones-2014-paraguay-zonas-de-riesgo-inundaciones-en-asunci-n-cotas-64-e) | No verificado (no abrí el PDF) | Mapa de cotas | Cota 64 e inferiores | PDF de 1,1 MB descargable; no son capas |

**Lo que dicen en conjunto:** los tres cálculos independientes de niveles extremos (BID, MOPC-Tacumbú, ABT-97 vía Deltares) coinciden dentro de ±0,2 m hasta T=100 (≈62,7–62,9 msnm). Ninguno publica sus capas.

---

## 2. Cotas de defensa, de diseño y del terreno (msnm)

| Elemento | Cota (msnm) | Qué dice la fuente | Fuente |
|---|---|---|---|
| Cero del hidrómetro, Puerto de Asunción | **54,04** (valor histórico) · 54,1073 (medición 2024) | La diferencia de ~7 cm "es prácticamente insignificante" | [CEMIT-UNA](https://cemit.una.py/verificaron-valor-de-la-cota-cero-del-rio-paraguay) |
| Referencia de ese cero | — | "54.04 msnm (referido al mareógrafo de Mar del Plata = 0)" | [MOPC-Tacumbú, 4.2](https://prvtacumbu.mopc.gov.py/static/pdf/componente2/Analisishidraulico.pdf) |
| Máximo histórico, 29-05-1983 (9,01 m) | **63,05** | "cubre todo el Banco San Miguel e incluso parte de la margen izquierda hacia la ciudad" | [MGAS MOPC-Banco Mundial](https://documents1.worldbank.org/curated/en/099041924182530451/pdf/P1753201fddac30d918ef01dcfda72a39a5.pdf) |
| **Costanera Norte, 1ª etapa** (Colón–Gral. Santos, 2010–2012), coronamiento | **64,15** | "previendo 1,15 m por encima del nivel máximo del Río Paraguay registrado que es 63.00". Terraplén de 9 m de alto promedio | [Zabrodiec et al., 2020](https://repositorio.conacyt.gov.py/bitstream/handle/20.500.14066/3807/PINV15-957art.pdf?isAllowed=y&sequence=1) |
| **Costanera Norte, 2ª etapa**, coronamiento | **64** | Terraplén refulado, 5 m de alto promedio, "coronamiento de 40 metros a cota 64 msnm" | [PMFC actualización 2017, III.1.1](https://asuparticipa.cds.com.py/documents/PLAN_MAESTRO_FRANJA_COSTERA_2017.pdf) |
| **Costanera Sur**, terraplén | **64** (mínimo) | "altura mínima de cota 64 msnm no inundable" | [AII Ingeniería (fiscalizadora)](https://www.aii.com.py/proyectos/costanera-sur) |
| **Franja Costera Bañado Sur**, rellenos fases 1 y 2 (MOPC, 2018) | **+64** | Unas 95 ha y 52 ha "hasta la cota +64 m" | [BID, cap. 7](https://publications.iadb.org/publications/spanish/document/Riesgo-de-inundacion-en-banados-de-Asuncion-efectos-del-cambio-climatico.pdf) |
| **Regla "cota 64"** — Ordenanza JM 112/99, Franja Costera Norte | **+64 RNM** | Art. 12c: zona urbanizable = "tierra saneada y rellenada por encima de la cota +64 m RNM". Art. 22: relleno "hasta una cota mínima de +64 m" | [Transcripción de la ordenanza](https://relacionespublicas.com.py/legui/pub.php?cat=9&idPub=1130) (el [PDF oficial](https://www.asuncion.gov.py/wp-content/uploads/2016/03/ORD-1999-112.pdf) es un escaneo sin texto) |
| "Cota de seguridad" del Plan Maestro | **64** | "equivale a un periodo de retorno entre 500 y 1000 años" | [Deltares/BM, 4.4](https://documents1.worldbank.org/curated/en/626331603964881341/pdf/Sistema-de-Apoyo-a-la-Toma-de-Decisions-para-la-Reducci%C3%B3n-del-Riesgo-de-Inundaci%C3%B3n-en-el-Marco-del-Plan-Maestro-de-la-Franja-Costera-PMFC-de-Asunci%C3%B3n.pdf) |
| Población en riesgo según el Plan Maestro | bajo **+63** | "poblaciones en riesgo situadas bajo la cota +63"; "cota de inundación máxima (+63m)" | [PMFC 2017, cap. II y III.3](https://asuparticipa.cds.com.py/documents/PLAN_MAESTRO_FRANJA_COSTERA_2017.pdf) |
| Límite "inundable, no apto para ser habitado" | bajo **62** | "por debajo de la cota de 62 m se considera inundable" | [BID, cap. 3](https://publications.iadb.org/publications/spanish/document/Riesgo-de-inundacion-en-banados-de-Asuncion-efectos-del-cambio-climatico.pdf) |
| Ordenanza 534/15 (según la cita el MGAS) | bajo **+57,19 RNM** | "son Zonas inundables las tierras situadas por debajo de la Cota +57,19 RNM" — no coincide con la regla de 64 | [MGAS](https://documents1.worldbank.org/curated/en/099041924182530451/pdf/P1753201fddac30d918ef01dcfda72a39a5.pdf) |
| **Bañados Norte y Sur** en general | bajo **64** | "2.000 hectáreas que ocupan los Bañados Norte y Sur, ubicados bajo la cota 64 msnm" | [Deltares/BM, 1.1.2](https://documents1.worldbank.org/curated/en/626331603964881341/pdf/Sistema-de-Apoyo-a-la-Toma-de-Decisions-para-la-Reducci%C3%B3n-del-Riesgo-de-Inundaci%C3%B3n-en-el-Marco-del-Plan-Maestro-de-la-Franja-Costera-PMFC-de-Asunci%C3%B3n.pdf) |
| **Bañado Sur**, barrios a consolidar | **+60 a +63** | 61,9 ha, 2.551 viviendas "entre cota +60 /+63" | [PMFC 2017, Fig. III.3](https://asuparticipa.cds.com.py/documents/PLAN_MAESTRO_FRANJA_COSTERA_2017.pdf) |
| Bañado Sur, "cota segura" dentro del pólder propuesto | **59,2** | Solo vale si se construyen dique, compuertas y bombas | [Informe MOPC PR-T1243, 3.1.2](https://prvtacumbu.mopc.gov.py/static/pdf/componente2/InformeRiesgos.pdf) |
| **Banco San Miguel** | bajo **+62**; ribera a **+57,30** | "zonas inundables" | [MGAS](https://documents1.worldbank.org/curated/en/099041924182530451/pdf/P1753201fddac30d918ef01dcfda72a39a5.pdf) |
| Terrenos junto a Costanera Norte (antes de rellenar) | ≈ **60** | "La elevación actual es de alrededor de 60 msnm, la cual se elevará a un nivel mínimo de 64" | [Deltares/BM, 5.2.1](https://documents1.worldbank.org/curated/en/626331603964881341/pdf/Sistema-de-Apoyo-a-la-Toma-de-Decisions-para-la-Reducci%C3%B3n-del-Riesgo-de-Inundaci%C3%B3n-en-el-Marco-del-Plan-Maestro-de-la-Franja-Costera-PMFC-de-Asunci%C3%B3n.pdf) |
| Borde hacia el río del Puerto (Plaza Mirador) | bajo **63** | "el borde hacia el río está por debajo de la cota 63 msnm" | Mismo documento, medida 6 |
| **Chacarita Baja** y Parque Caballero bajo | bajo **64** | Parque bajo "a una cota menor de 64"; Chacarita Baja es "zona inundable" | [MGAS](https://documents1.worldbank.org/curated/en/099041924182530451/pdf/P1753201fddac30d918ef01dcfda72a39a5.pdf) |
| Barrera del Puerto de Asunción | ≈ 8 m de hidrómetro (≈ 62,0 msnm, cálculo propio) | "en esa altitud se ubica la barrera de protección del Puerto de Asunción" | [ABC Color, 15-12-2026](https://www.abc.com.py/nacionales/2026/12/15/video-el-rio-paraguay-sube-25-centimetros-en-un-dia-y-supera-los-7-metros) |
| Ciudad de Asunción, promedio | **70** | "cota promedio de 70 msnm" | [Deltares/BM, 1.1.1](https://documents1.worldbank.org/curated/en/626331603964881341/pdf/Sistema-de-Apoyo-a-la-Toma-de-Decisions-para-la-Reducci%C3%B3n-del-Riesgo-de-Inundaci%C3%B3n-en-el-Marco-del-Plan-Maestro-de-la-Franja-Costera-PMFC-de-Asunci%C3%B3n.pdf) |

### Umbrales de alerta en el hidrómetro (las fuentes no coinciden)

| Fuente | Alerta | Crítico / roja | Desastre |
|---|---|---|---|
| DMH, citada por [MOPC-Tacumbú 2020, Tabla 4](https://prvtacumbu.mopc.gov.py/static/pdf/componente2/Analisishidraulico.pdf) | 5,00 m (59,04) | 5,50 m (59,54) | 6,50 m (60,54) |
| [Portal Municipal de Emergencia, 2026](https://emergencia.asuncion.gov.py/) | amarilla 4,50 m | roja 5,50 m | — |
| [La Nación, 2-01-2016](https://www.lanacion.com.py/2016/01/02/nivel-de-las-aguas) y [26-05-2019](https://www.lanacion.com.py/pais/2019/05/26/rio-paraguay-asuncion-a-46-cm-del-desastre/) | 4,5 m | — | 8 m |
| R. Monte Domecq, citado en el [MGAS](https://documents1.worldbank.org/curated/en/099041924182530451/pdf/P1753201fddac30d918ef01dcfda72a39a5.pdf) | "inundación en Asunción, técnicamente, cuando el río supera… 5 metros" | — | — |

---

## 3. Crecida → nivel en el hidrómetro → hasta dónde llegó el agua

| Crecida | Nivel en el hidrómetro (fecha) | Hasta dónde llegó el agua | Fuente |
|---|---|---|---|
| **1905** | 8,80 m (junio) | Sin calles nombradas | [MSPBS, "Grandes inundaciones en el Paraguay"](https://www.mspbs.gov.py/dependencias/portal/adjunto/ae9496-GrandesInundacionesenelParaguay.pdf) |
| **1909** | Sin dato | "el nivel del río llegó hasta la calle Montevideo" | Mismo documento |
| **1983** (récord) | **9,01 m** (29-05-1983) | Calle **Colón esquina Paraguayo Independiente**. Fachada hacia el río del **Palacio de Gobierno**. Instalaciones de la **Aduana** tomadas por completo. Chacarita, Bañado Norte y Bañado Sur con agua "hasta el techo" | [ABC Color, 22-10-2026](https://www.abc.com.py/nacionales/2026/10/22/video-asi-fue-la-historica-crecida-de-1983/); nivel y fecha: [DMH](https://www.meteorologia.gov.py/nivel-rio/indexconvencional.php) |
| 1983 | 9,01 m | **Presidente Franco y Colón**, a unos 400 m de Stella Maris (recuerdo de vecinos). **32 Proyectada y Antequera** (barrio Santa Ana). **Bartolomé Coronel y De la Residenta** (barrio Varadero) | [Última Hora, 1-06-2019](https://www.ultimahora.com/continua-subida-del-rio-paraguay-trae-nuevo-fantasmas-1983-n2823054) |
| 1983 | 9,01 m | "las aguas llegaron hasta la **cancha del club Deportivo Sajonia**" (J. Rubiani). Todo el **Banco San Miguel** cubierto | [MSPBS](https://www.mspbs.gov.py/dependencias/portal/adjunto/ae9496-GrandesInundacionesenelParaguay.pdf); [MGAS](https://documents1.worldbank.org/curated/en/099041924182530451/pdf/P1753201fddac30d918ef01dcfda72a39a5.pdf) |
| **1992** | 8,55 m (junio; 8,54 en mayo) | Sin calles nombradas. 70.000 personas afectadas en el Gran Asunción | [MSPBS](https://www.mspbs.gov.py/dependencias/portal/adjunto/ae9496-GrandesInundacionesenelParaguay.pdf) |
| **1997–1998** | 7,5 m (1997, según MSPBS) | Sin calles nombradas. Al 7-05-1998: unas 4.000 familias de Asunción en 84 campamentos | [MSPBS](https://www.mspbs.gov.py/dependencias/portal/adjunto/ae9496-GrandesInundacionesenelParaguay.pdf); [OCHA, informe n.º 4](https://www.unocha.org/publications/report/paraguay/paraguay-el-ni%C3%B1o-floods-ocha-situation-report-no-4) |
| **2014** | **7,38 m** (10-07-2014) | Sin calles nombradas. Bañados Norte, Sur y Tacumbú; más de 17.500 familias | [Última Hora, 21-07-2014](https://www.ultimahora.com/el-rio-paraguay-baja-16-cm-su-pico-maximo-asuncion-n813848) |
| **2015–2016** | 7,61 m (≈22-12-2015) | Calle **Teniente Bozzano**, en el acceso al **Club Deportivo Sajonia**: bolsas de arena y muros; 40 % del club bajo agua | [Última Hora, 22-12-2015](https://www.ultimahora.com/la-crecida-del-rio-alcanza-761-m-asuncion-la-peor-riada-2000-n954058) |
| 2015–2016 | **7,88 m** (≈30-12-2015, pico) | **Ita Enramada:** el río "a medio metro de la avenida Juan Domingo Perón". **Puerto y Avenida Costanera:** "a centímetros de ser alcanzados". La bahía "cubrió todo el sector de playa". **Bañado Norte:** "a solo un metro de la avenida Gervasio Artigas" | [ABC Color, 30-12-2015](https://www.abc.com.py/edicion-impresa/locales/las-aguas-amenazan-con-inundar-el-puerto-y-la-costanera-de-asuncion-1440512.html) |
| **2019** | **7,58 m** (máximo de mayo) | Barrio **Jukyty** entero (unas 855 familias) | [DMH, boletín de junio 2019](https://www.meteorologia.gov.py/wp-content/uploads/2019/07/BOLETIN-HIDROLOGICO-JUNIO-2019.pdf); [tesis Pereira](https://www.conacyt.gov.py/sites/default/files/Tesis_Ricardo_Pereira.pdf) |
| 2019 | 7,57 m (29-05-2019) | Sin calles. 14.823 familias desplazadas en total. En refugios, 12.802: Bañado Sur 6.521, Bañado Norte 4.404, Chacarita 1.877 | [Municipalidad, Boletín n.º 8](https://www.asuncion.gov.py/wp-content/uploads/2019/05/BOLETI%cc%81N-N%c2%b08.pdf) |
| 2019 | 7,54 m (1-06-2019) | Parte de la calle **Stella Maris** clausurada. Santa Ana: agua en **34 Proyectada y Antequera** (1,5 cuadras menos que en 1983). Varadero: media cuadra menos que en 1983 | [Última Hora, 1-06-2019](https://www.ultimahora.com/continua-subida-del-rio-paraguay-trae-nuevo-fantasmas-1983-n2823054) |
| **Diciembre 2026** (en curso) | 6,82 m (14-12-2026) | 6.935 familias desplazadas: Bañado Sur 3.667, Bañado Norte 2.653, Chacarita 375. Proyección municipal: 8,20 m a fin de diciembre | [Municipalidad de Asunción, 14-12-2026](https://www.asuncion.gov.py/dggrrd/rio-paraguay-sigue-en-ascenso-y-podria-alcanzar-los-820-metros-a-finales-de-diciembre-en-asuncion) |
| Diciembre 2026 | **7,10 m** (15-12-2026) | **Avenida Stella Maris** cubierta y cerrada entre **Díaz de Pefaur** y **Don Bosco** (edificio de Aduana), frente a las oficinas de Gobierno del Puerto. Barrio **San Jerónimo** evacuado. El agua está 1 m por debajo de la barrera del puerto | [ABC Color, 15-12-2026](https://www.abc.com.py/nacionales/2026/12/15/video-el-agua-cubre-la-avenida-stella-marys-y-llega-a-las-oficinas-de-gobierno/); nivel: [DMH](https://www.meteorologia.gov.py/nivel-rio/indexconvencional.php) |

**Puntos de control más útiles:** Stella Maris se moja con 7,1–7,5 m (2019 y 2026). El acceso al Club Deportivo Sajonia sobre Tte. Bozzano, con 7,6 m (2015). Colón y Paraguayo Independiente, con 9,0 m (1983).

### Fechas con imagen Landsat 8 y lectura del hidrómetro (tesis Pereira, Tabla 2)

| Fecha | Hidrómetro (m) | Fecha | Hidrómetro (m) | Fecha | Hidrómetro (m) |
|---|---|---|---|---|---|
| 09-07-2013 | 5,00 | 22-01-2016 | 7,01 | 11-03-2018 | 5,40 |
| 20-06-2014 | 6,62 | 03-03-2016 | 5,97 | 16-04-2018 | 5,30 |
| 26-07-2014 | 7,14 | 16-07-2016 | 4,18 | 25-08-2018 | 3,80 |
| 02-09-2014 | 5,55 | 15-02-2017 | 2,19 | 07-12-2018 | 5,92 |
| 19-06-2015 | 5,50 | 31-03-2017 | 1,70 | 04-06-2019 | 7,44 |
| 10-07-2015 | 4,88 | 11-07-2017 | 4,12 | 05-07-2019 | 5,58 |
| 04-10-2015 | 3,18 | 20-02-2018 | 5,10 | | |
| **29-12-2015** | **7,88** | | | | |

Fuente: [tesis Pereira, Tabla 2](https://www.conacyt.gov.py/sites/default/files/Tesis_Ricardo_Pereira.pdf). La tesis usa cero = 54,05.

---

## 4. Productos satelitales de mancha de inundación

| Producto | Sensor y detalle | ¿Cubre 2014 / 2015-16 / 2019 / 2026 en Paraguay? | Acceso | ¿Gratis? |
|---|---|---|---|---|
| **Carta Internacional "Espacio y Grandes Desastres"** | Varios satélites, a pedido | **2019: sí.** Activación 609 (17-05-2019), pedida por la SEN, 34 productos, entre ellos "Flood impact in Asuncion" del 23 y 24-05-2019. **2014 y 2015-16: no** figuran entre las activaciones del área (solo 2007, 2012 y 2019). **2026: no** hay activación para Paraguay en la lista de inundaciones al 15-12-2026 | [Activación 609](https://disasterscharter.org/activations/flood-in-paraguay-activation-609-) · [lista](https://disasterscharter.org/activations?disaster=flood) | Los mapas se ven gratis en la página. Los datos van a organizaciones registradas |
| **Global Flood Database** (Cloud to Street / DFO) | MODIS, **250 m**, desde el año 2000; 913 eventos | **2015: sí** — "El Niño Floods (2015), Paraguay & Uruguay" es uno de los eventos destacados. 2014, 2019 y 2026: no verificado | [global-flood-database.cloudtostreet.ai](https://global-flood-database.cloudtostreet.ai/) | Sí. Descarga GeoTIFF por evento |
| **Copernicus GFM** (Global Flood Monitoring) | Sentinel-1 (radar), mundial, casi en tiempo real. 10 capas, entre ellas "Observed Flood Extent". Tiene una "Exclusion Mask" que deja fuera zonas urbanas y vegetación densa | Cobertura mundial continua; no confirmé fechas concretas sobre Asunción | [Documentación](https://extwiki.eodc.eu/en/GFM) · [portal](https://portal.gfm.eodc.eu/) · [API](https://api.gfm.eodc.eu/v2/) | Sí ("freely available") |
| **JRC Global Surface Water** | Landsat, **30 m**. Versión 1.5 cubre 1984–2024. Capas: ocurrencia, extensión máxima, historia mensual | 2014, 2015-16 y 2019: dentro del período. 2026: fuera (llega a 2024) | [Descarga](https://global-surface-water.appspot.com/download) · Earth Engine `JRC/GSW1_4/MonthlyHistory` | Sí, "free of charge, without restriction of use" |
| **Landsat 8 + NDWI** (método de la tesis Pereira) | 30 m | 21 fechas 2013–2019 ya emparejadas con el hidrómetro (tabla de arriba) | [Tesis](https://www.conacyt.gov.py/sites/default/files/Tesis_Ricardo_Pereira.pdf) | Las imágenes Landsat son gratis; las manchas de la tesis no están publicadas |
| **Portal Municipal de Emergencia (2026)** | No es satélite: mapa de refugios y serie diaria del río con exportación CSV | 2026 | [emergencia.asuncion.gov.py](https://emergencia.asuncion.gov.py/) | Sí. No publica mancha de agua |
| **Desastres Anunciados** (sitio no oficial) | Huella de crecidas pasadas por radar + estimación del "terreno más bajo que el río de hoy" con el nivel de la DINAC y la cota 64 | 2026 | [Zonas afectadas](https://desastresanunciados.org/zonas-inundables/) | Sí. Avisa que en Asunción es un cálculo, "no agua vista" |

---

## 5. Advertencias para la simulación

1. **Los rellenos cambiaron el terreno.** La Costanera Norte (64,15 y 64) y los rellenos de la Franja Costera no existían en 1983 ni en 1992. El propio BID tuvo que agregar a mano rellenos "que aún no se encuentran reflejados en los modelos digitales del terreno de bases de datos globales" ([BID, 3.3](https://publications.iadb.org/publications/spanish/document/Riesgo-de-inundacion-en-banados-de-Asuncion-efectos-del-cambio-climatico.pdf)).
2. **La Costanera Norte no es un dique cerrado.** "Cierra parte de la llanura de inundación (aunque hay algunas conexiones entre el río y la llanura de inundación detrás de ella)" ([Deltares/BM, medida 10](https://documents1.worldbank.org/curated/en/626331603964881341/pdf/Sistema-de-Apoyo-a-la-Toma-de-Decisions-para-la-Reducci%C3%B3n-del-Riesgo-de-Inundaci%C3%B3n-en-el-Marco-del-Plan-Maestro-de-la-Franja-Costera-PMFC-de-Asunci%C3%B3n.pdf)). El BID modeló "los pasos bajo la costanera norte de las quebradas".
3. **La Costanera Sur tampoco protege todo el Bañado Sur.** Al sur de la planta de ESSAP la traza va por las islas y pierde "esta posible condición de defensa costera" ([PMFC 2017, III.1.2](https://asuparticipa.cds.com.py/documents/PLAN_MAESTRO_FRANJA_COSTERA_2017.pdf)).
4. **Las cotas locales usan otro cero que los modelos globales.** Las cotas paraguayas se refieren al mareógrafo de Mar del Plata ([MOPC-Tacumbú](https://prvtacumbu.mopc.gov.py/static/pdf/componente2/Analisishidraulico.pdf)). [INFERENCIA] Los modelos globales (SRTM, ALOS, Copernicus) usan un geoide, así que puede haber un desfase vertical; no encontré su valor.
5. **Parte del agua es de lluvia, no del río.** La Municipalidad atribuyó las primeras evacuaciones de la Chacarita en diciembre 2026 a lluvias y desagües tapados ([informe de situación n.º 62](https://desastresanunciados.org/situacion/2026-12-14-diario/), que cita a la Municipalidad, 2-12-2026).
6. **El radar casi no ve agua entre casas.** GFM excluye zonas urbanas por diseño ([GFM, tabla 1](https://extwiki.eodc.eu/GFM/PDD/Introduction)).
7. **Hay errores de imprenta en algunas fuentes.** El MGAS escribe "9.07 m" para 1983 pero da la cota 63,05, que corresponde a 9,01. Última Hora (2015) escribe "9,10 m". El TFG de la FIUNA da cotas 62,00 (1992) y 61,00 (2016), que no coinciden con 54,04 + 8,55 = 62,59 ni con 54,04 + 7,88 = 61,92. En la Tabla 6 de la tesis de Pereira la columna acumulada no suma (998 + 617 ≠ 1.253); copié los valores tal como están.

---

## 6. No verificado

- **Copernicus EMS (Rapid Mapping):** la página de activaciones carga con JavaScript y no pude filtrar por Paraguay. No sé si hubo activaciones para 2014, 2015-16, 2019 o 2026. Probé `mapping.emergency.copernicus.eu/activations/`.
- **UNOSAT:** no encontré ningún producto sobre Paraguay en unosat.org. No puedo afirmar que no exista.
- **Carta Internacional, 2014 y 2015-16:** me baso en la lista "Other activations in this area" de la activación 609; no revisé año por año.
- **Global Flood Database:** el sitio dio error al listar eventos por país. No confirmé qué eventos de Paraguay tiene aparte del de 2015, ni el año final de la base.
- **Copernicus GFM:** no confirmé la resolución (se cita 20 m) ni desde qué fecha hay archivo; tampoco si detectó agua en Asunción en 2019 o 2026.
- **Capas descargables del BID / IHCantabria:** no encontré enlace. No pregunté al BID ni al MOPC.
- **Atlas PNUD/SEN 2020:** no dice qué modelo de elevación usó. La copia leída está en un sitio de terceros; no encontré la versión en sen.gov.py.
- **Mapa Cruz Roja/IFRC 2014 "cotas 64 e inferiores":** confirmé que existe en ReliefWeb, no abrí el PDF.
- **Mapas MapAction 2016 del Bañado Sur** y el **storymap "Estimación multitemporal de áreas con riesgo de inundación"** (Asunción): aparecieron en la búsqueda, no pude leer su contenido.
- **Ordenanza 34/96** (Plan Maestro), **534/15** (cota +57,19) y **163/18** (Plan Regulador): no leí los textos; la 534/15 la cito por lo que dice el MGAS.
- **Ordenanza 112/99:** el texto proviene de una transcripción de terceros; el PDF municipal es un escaneo que no pude leer.
- **Cota de diseño de la Costanera Sur según el MOPC:** la cifra (64) viene de la fiscalizadora AII y del BID, no de un plano del MOPC.
- **Cota exacta de la barrera del Puerto:** ABC dice "ocho metros" de hidrómetro; no hay dato topográfico.
- **Cota del terreno de Chacarita Alta, Sajonia, Lambaré y Mariano Roque Alonso:** sin cifra en las fuentes leídas.
- **1992 y 1998:** no encontré calles ni puntos alcanzados. Tampoco el pico de 1998 en Asunción.
- **2014:** no encontré calles alcanzadas con el pico de 7,38 m.
- **La Recova, Club Mbiguá, Lambaré, Mariano Roque Alonso:** ninguna fuente leída dice hasta dónde llegó el agua allí con un nivel dado. La Nación (2-01-2016, 7,86 m) solo trae una foto rotulada "La zona del Mbigua".
- **Primer afectado de diciembre 2026 (Jukyty, zona Primavera, 1-12):** lo tomo del informe de Desastres Anunciados, que cita un Facebook municipal que no abrí.
- **Avenidas a "medio metro" y "un metro" del río (ABC, 2015):** el texto no aclara si es distancia horizontal o desnivel.
- **Modelo CNR-CMMAH:** solo leí la presentación de 2005; no sé si sigue en uso ni si produjo mapas.
- **Desfase vertical entre las cotas paraguayas y los modelos globales:** sin dato.

---

**Próximo paso (2 minutos):** abrí la [Tabla 2 de la tesis de Pereira](https://www.conacyt.gov.py/sites/default/files/Tesis_Ricardo_Pereira.pdf) (pág. 70) y elegí la fecha del 29-12-2015 (7,88 m) como primer caso de validación: es el nivel más alto con imagen satelital y con calles descritas por ABC ese mismo día.
