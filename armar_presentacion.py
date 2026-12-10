"""Presentacion oral de 20 minutos (python-pptx). Cada diapositiva lleva guion en las notas del orador."""
import pandas as pd
from pptx import Presentation
from pptx.util import Inches, Pt, Emu
from pptx.dml.color import RGBColor
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR
from pptx.enum.shapes import MSO_SHAPE
from pptx.chart.data import CategoryChartData
from pptx.enum.chart import XL_CHART_TYPE, XL_LEGEND_POSITION, XL_LABEL_POSITION

INK = RGBColor(0x1F, 0x23, 0x28); AMBAR = RGBColor(0xF5, 0xB3, 0x01); AMBAR_OSC = RGBColor(0xB7, 0x79, 0x00)
GRIS = RGBColor(0x5B, 0x64, 0x70); CARD = RGBColor(0xF3, 0xF4, 0xF6); BLANCO = RGBColor(255, 255, 255)
VERDE = RGBColor(0x04, 0x80, 0x4A)

prs = Presentation(); prs.slide_width = Inches(13.333); prs.slide_height = Inches(7.5)
BLANK = prs.slide_layouts[6]

def fondo(s, color):
    f = s.background.fill; f.solid(); f.fore_color.rgb = color

def texto(s, x, y, w, h, txt, size=16, bold=False, color=INK, align=PP_ALIGN.LEFT, anchor=MSO_ANCHOR.TOP, font="Calibri", name=None):
    tb = s.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h)); tf = tb.text_frame; tf.word_wrap = True
    tf.margin_left = tf.margin_right = tf.margin_top = tf.margin_bottom = 0; tf.vertical_anchor = anchor
    lineas = txt if isinstance(txt, list) else [txt]
    for i, l in enumerate(lineas):
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph(); p.alignment = align
        r = p.add_run(); r.text = l; r.font.size = Pt(size); r.font.bold = bold; r.font.color.rgb = color; r.font.name = font
        p.space_after = Pt(6)
    if name: tb.name = name
    return tb

def caja(s, x, y, w, h, fill=CARD, shape=MSO_SHAPE.ROUNDED_RECTANGLE):
    sh = s.shapes.add_shape(shape, Inches(x), Inches(y), Inches(w), Inches(h)); sh.fill.solid(); sh.fill.fore_color.rgb = fill
    sh.line.fill.background(); sh.shadow.inherit = False
    if shape == MSO_SHAPE.ROUNDED_RECTANGLE: sh.adjustments[0] = 0.06
    return sh

def titulo(s, txt, sub=None):
    texto(s, 0.7, 0.45, 11.9, 0.8, txt, 34, True, name="Titulo")
    if sub: texto(s, 0.7, 1.2, 11.9, 0.4, sub, 16, False, GRIS)

def numero(s, n):
    texto(s, 12.1, 6.95, 0.6, 0.3, str(n), 11, False, GRIS, PP_ALIGN.RIGHT)

def nueva(notas, oscuro=False):
    s = prs.slides.add_slide(BLANK); fondo(s, INK if oscuro else BLANCO)
    s.notes_slide.notes_text_frame.text = notas
    return s

def stat(s, x, y, w, grande, chico, fill=CARD, c1=INK, c2=GRIS):
    caja(s, x, y, w, 1.9, fill)
    texto(s, x + 0.25, y + 0.2, w - 0.5, 0.9, grande, 40, True, c1, name="Cifra")
    texto(s, x + 0.25, y + 1.1, w - 0.5, 0.7, chico, 14, False, c2)

# ---------- 1 Portada ----------
s = nueva("""[0:00 - 1:00] Buenos días. Somos el grupo de la sección 302 y les presentamos nuestro trabajo final de Fundamentos de Data Science: una solución completa para predecir la demanda de taxis amarillos de Nueva York.
Trabajamos con datos reales y públicos de la Comisión de Taxis y Limusinas de la ciudad, la TLC, de enero de 2024. Todo lo que van a ver se ejecutó de verdad sobre una base de datos PostgreSQL con casi tres millones de viajes.
Vamos a recorrer las cinco etapas del enunciado: el problema, las consultas SQL, la seguridad, la modelación y la implementación en Python.""", True)
texto(s, 0.9, 1.9, 8, 0.4, "TRABAJO FINAL · FUNDAMENTOS DE DATA SCIENCE", 14, True, AMBAR)
texto(s, 0.9, 2.5, 10.5, 2.0, ["Predicción de la demanda", "de taxis amarillos de Nueva York"], 48, True, BLANCO, name="Titulo")
texto(s, 0.9, 4.6, 10.5, 0.8, "Una solución de Data Science con datos de la Comisión de Taxis y Limusinas (TLC)", 20, False, RGBColor(0xD1, 0xD5, 0xDB))
texto(s, 0.9, 5.55, 11, 1.4, ["Fundamentos de Data Science · Sección 302 · Profesor Héctor Manuel Belmar Garrido", "Integrantes: Agustín Zúñiga, Bastián Alarcón, Illam de las Riberas y Daniel Tapia"], 16, False, RGBColor(0xD1, 0xD5, 0xDB))
caja(s, 0.9, 0.55, 3.5, 1.0, BLANCO)
s.shapes.add_picture("recursos/utem.png", Inches(1.0), Inches(0.62), height=Inches(0.86))
caja(s, 10.3, 0.7, 2.2, 2.2, AMBAR, MSO_SHAPE.OVAL)
texto(s, 10.3, 1.3, 2.2, 1.0, "2,87 M", 34, True, INK, PP_ALIGN.CENTER)
texto(s, 10.3, 2.0, 2.2, 0.6, "viajes analizados", 14, False, INK, PP_ALIGN.CENTER)

# ---------- 2 Problema ----------
s = nueva("""[1:00 - 3:00] La TLC es la agencia pública de Nueva York, creada en 1971, que da licencias y regula el transporte de pasajeros por contrato. Cada mes publica los registros de viajes de los taxis: hora, zonas, distancia, tarifas y propinas.
El problema es que la demanda cambia mucho según la zona, la hora y el clima, y sin analizarlo la planificación del servicio se basa en intuición.
Nuestra pregunta es: ¿dónde y a qué hora se necesitan taxis, y qué tan bien se puede anticipar?
Para responderla integramos tres fuentes distintas: los viajes, en formato Parquet, con 2,96 millones de registros; la tabla de 265 zonas, en CSV; y el clima por hora de enero de 2024, que obtuvimos desde una API de Open-Meteo.
Aclaramos que es un proyecto académico: no decimos que la TLC use esta solución.""")
titulo(s, "El problema: la demanda de taxis varía mucho", "¿Dónde y cuándo se necesitan taxis, y qué tan bien se puede anticipar?")
cards = [("Viajes de taxi amarillo", "Parquet", "2.964.624 viajes de enero de 2024 (TLC)"),
         ("Zonas de la ciudad", "CSV", "265 zonas con barrio y tipo de servicio (TLC)"),
         ("Clima por hora", "API (JSON)", "744 horas de temperatura, lluvia y viento (Open-Meteo)")]
for i, (a, b, c) in enumerate(cards):
    x = 0.7 + i * 4.1
    caja(s, x, 2.2, 3.8, 3.2)
    texto(s, x + 0.3, 2.45, 3.2, 0.4, b, 14, True, AMBAR_OSC)
    texto(s, x + 0.3, 2.95, 3.2, 0.9, a, 24, True)
    texto(s, x + 0.3, 3.95, 3.2, 1.2, c, 16, False, GRIS)
texto(s, 0.7, 5.9, 11.9, 0.8, "Tres fuentes, tres formatos: el desafío es integrarlas en una sola base confiable.", 18, True)
numero(s, 2)

# ---------- 3 Arquitectura ----------
s = nueva("""[3:00 - 4:30] Esta es la arquitectura de la solución. A la izquierda, las tres fuentes. En el centro, el proceso ETL: extraer, transformar y cargar, escrito en Python con el script cargar_datos.
Los viajes se cargan con el comando COPY de PostgreSQL, que es mucho más rápido que insertar fila por fila. De 2.964.624 registros leídos, cargamos 2.867.721; los 96.903 restantes, un 3,3 %, se descartaron por reglas de calidad que vemos en un momento.
A la derecha, la base PostgreSQL 17 con 8 tablas, de la que salen las consultas SQL, el análisis con Pandas y el modelo predictivo. Cada carga queda anotada en una tabla de trazabilidad.""")
titulo(s, "Arquitectura: de tres fuentes a una base PostgreSQL")
def bloque(x, y, w, h, t1, t2, fill=CARD, c1=INK, c2=GRIS):
    caja(s, x, y, w, h, fill); texto(s, x + 0.2, y + 0.15, w - 0.4, 0.5, t1, 18, True, c1); texto(s, x + 0.2, y + 0.7, w - 0.4, h - 0.8, t2, 14, False, c2)
bloque(0.7, 1.9, 3.2, 1.3, "Parquet: viajes", "2.964.624 filas")
bloque(0.7, 3.4, 3.2, 1.3, "CSV: zonas", "265 zonas")
bloque(0.7, 4.9, 3.2, 1.3, "API: clima", "744 horas")
for y in (2.45, 3.95, 5.45):
    f = s.shapes.add_shape(MSO_SHAPE.RIGHT_ARROW, Inches(4.05), Inches(y), Inches(0.6), Inches(0.35)); f.fill.solid(); f.fill.fore_color.rgb = AMBAR; f.line.fill.background()
bloque(4.8, 1.9, 3.6, 4.3, "ETL en Python", "1. Extraer\n2. Transformar: reglas de calidad\n3. Cargar con COPY\n\n2.867.721 viajes cargados\n96.903 descartados (3,3 %)", INK, BLANCO, RGBColor(0xD1, 0xD5, 0xDB))
f = s.shapes.add_shape(MSO_SHAPE.RIGHT_ARROW, Inches(8.55), Inches(3.85), Inches(0.6), Inches(0.35)); f.fill.solid(); f.fill.fore_color.rgb = AMBAR; f.line.fill.background()
bloque(9.3, 1.9, 3.4, 4.3, "PostgreSQL 17", "8 tablas\n470 MB\n\nConsultas SQL\nSeguridad\nPandas y modelo", AMBAR, INK, INK)
numero(s, 3)

# ---------- 4 Modelo de datos ----------
s = nueva("""[4:30 - 6:00] Este es el modelo de la base de datos. En el centro, la tabla viaje, con una fila por viaje. Alrededor, tablas pequeñas: proveedor, tipo de pago y tipo de tarifa, que guardan la descripción de cada código una sola vez en vez de repetirla en millones de filas; la tabla zona, relacionada dos veces con viaje, como punto de recogida y como destino; y el clima por hora.
Normalizamos hasta tercera forma normal. Además, las claves foráneas y las restricciones CHECK hacen que la propia base rechace datos imposibles, como una distancia negativa o un viaje que termina antes de empezar.
Abajo a la derecha hay dos tablas de control, sin relaciones: etl_registro, que lleva la trazabilidad de las cargas, y auditoria_zona, que se llena sola con un trigger. En total son 8 tablas, cuando el mínimo era 4.""")
titulo(s, "Modelo de datos: 6 tablas relacionadas y 2 de control")
s.shapes.add_picture("resultados/g0_diagrama_er.png", Inches(2.9), Inches(1.4), height=Inches(5.7))
texto(s, 0.7, 2.2, 2.0, 3.5, ["Tercera forma normal", "Claves foráneas", "Restricciones CHECK"], 16, True)
numero(s, 4)

# ---------- 5 Calidad ----------
s = nueva("""[6:00 - 7:30] Antes de analizar, revisamos la calidad de los datos, y encontramos tres cosas.
Primero, no hay filas duplicadas y todas las zonas de los viajes existen en la tabla de zonas.
Segundo, descartamos 96.903 viajes, el 3,27 %, por valores imposibles: fechas fuera del mes, duración de cero o de más de cinco horas, distancia de cero o de más de cien millas, tarifa no positiva, o totales sobre 500 dólares. Esos umbrales son decisiones nuestras y son ajustables.
Tercero, 140.162 viajes venían con vacíos en pasajeros, tipo de tarifa y recargos. Descubrimos que son exactamente los de tipo de pago 0, los viajes Flex Fare según el diccionario oficial: todos los vacíos vienen del mismo tipo de registro. No los descartamos porque no afectan la demanda por zona y hora.
Un hallazgo curioso: la propina en efectivo casi no se registra, solo 128 de 439 mil viajes. Por eso solo la propina con tarjeta es confiable.""")
titulo(s, "Calidad de datos: revisar antes de confiar")
stat(s, 0.7, 1.8, 3.8, "96.903", "viajes descartados (3,27 %): valores imposibles")
stat(s, 4.75, 1.8, 3.8, "140.162", "viajes con vacíos, todos de tipo de pago 0 (Flex Fare)")
stat(s, 8.8, 1.8, 3.8, "0", "filas duplicadas; todas las zonas existen")
caja(s, 0.7, 4.1, 11.9, 2.5)
texto(s, 1.0, 4.3, 11.3, 2.2, ["Reglas de descarte: fecha fuera de enero de 2024, duración de 0 o más de 5 horas, distancia de 0 o más de 100 millas, tarifa no positiva, total sobre 500 dólares.",
    "Los umbrales son decisiones propias y ajustables.",
    "Propina en efectivo: solo 128 de 439.191 viajes la registran. Solo la propina con tarjeta es confiable."], 16)
numero(s, 5)

# ---------- 6 SQL: zonas ----------
q1 = pd.read_csv("resultados/consultas/Q1.csv", encoding="utf-8-sig")
s = nueva("""[7:30 - 9:30] Pasamos a la Etapa 2, las consultas SQL. Escribimos siete consultas de negocio, más otros comandos como vistas, índices y transacciones. Usan JOIN, subconsultas, CTE, funciones de ventana, HAVING y CASE.
Esta es la primera: las zonas con más demanda. Diez zonas reúnen cerca del 40 % de todos los viajes, y Manhattan concentra casi el 90 % de las recogidas. Los aeropuertos son especiales: JFK tiene tantos viajes como las zonas más céntricas, pero cada viaje deja 80,77 dólares, contra 27 de promedio.
También medimos el efecto de un índice. Con EXPLAIN ANALYZE comprobamos que PostgreSQL lo usa, y repitiendo la medición nueve veces, la mediana bajó de 215 a 40 milisegundos: unas 5,4 veces más rápido.""")
titulo(s, "SQL: la demanda se concentra en pocas zonas")
cd = CategoryChartData(); cd.categories = list(q1.zona)
cd.add_series("Viajes en enero", [int(v) for v in q1.viajes])
gf = s.shapes.add_chart(XL_CHART_TYPE.BAR_CLUSTERED, Inches(0.7), Inches(1.5), Inches(7.6), Inches(5.4), cd); ch = gf.chart
ch.has_legend = False; ch.has_title = False
ch.category_axis.reverse_order = True; ch.category_axis.tick_labels.font.size = Pt(12); ch.category_axis.tick_labels.font.color.rgb = INK
ch.value_axis.visible = False; ch.value_axis.has_major_gridlines = False; ch.value_axis.maximum_scale = 165000; ch.value_axis.minimum_scale = 0
pl = ch.plots[0]; pl.gap_width = 40; pl.has_data_labels = True
dl = pl.data_labels; dl.font.size = Pt(11); dl.font.color.rgb = INK; dl.number_format = '#,##0'; dl.number_format_is_linked = False; dl.position = XL_LABEL_POSITION.OUTSIDE_END
pl.series[0].format.fill.solid(); pl.series[0].format.fill.fore_color.rgb = AMBAR
stat(s, 8.7, 1.6, 3.9, "39,7 %", "de los viajes en solo 10 zonas")
stat(s, 8.7, 3.7, 3.9, "80,77 USD", "total promedio por viaje desde JFK (promedio general: 27,33)")
texto(s, 8.7, 5.85, 3.9, 0.9, "Índice en zona y hora: 215 ms → 40 ms (5,4 veces más rápido)", 14, True, AMBAR_OSC)
numero(s, 6)

# ---------- 7 SQL: patron diario ----------
q2 = pd.read_csv("resultados/consultas/Q2.csv", encoding="utf-8-sig")
sem = q2[q2.tipo_dia == "Dia de semana"].viajes_promedio_por_hora.astype(int).tolist()
fin = q2[q2.tipo_dia == "Fin de semana"].viajes_promedio_por_hora.astype(int).tolist()
s = nueva("""[9:30 - 11:00] La segunda consulta muestra el patrón diario de la demanda, y es clarísimo. En días de semana, la demanda sube desde las 6 de la mañana y llega a su máximo a las 18 horas, con casi 7 mil viajes por hora. En fin de semana el máximo es más temprano, a las 16 horas, y la madrugada es mucho más activa: a las 0 horas hay casi tres veces más viajes que en un día de semana.
Esto es útil para decidir cuándo conviene tener más taxis disponibles.
También medimos el clima con otra consulta. Con lluvia hay un 1 % menos de viajes por hora en días de semana y un 8 % menos en fin de semana. Pero las horas con lluvia fueron más cálidas, así que el efecto está mezclado con la temperatura y es pequeño en este mes.""")
titulo(s, "SQL: un patrón diario claro, distinto en fin de semana")
cd = CategoryChartData(); cd.categories = [str(h) for h in range(24)]
cd.add_series("Día de semana", sem); cd.add_series("Fin de semana", fin)
gf = s.shapes.add_chart(XL_CHART_TYPE.LINE_MARKERS, Inches(0.7), Inches(1.5), Inches(8.0), Inches(5.3), cd); ch = gf.chart
ch.has_legend = True; ch.legend.position = XL_LEGEND_POSITION.TOP; ch.legend.include_in_layout = False; ch.legend.font.size = Pt(13)
ch.category_axis.tick_labels.font.size = Pt(12); ch.value_axis.tick_labels.font.size = Pt(12)
ch.value_axis.major_gridlines.format.line.color.rgb = RGBColor(0xE5, 0xE7, 0xEB)
ch.value_axis.tick_labels.number_format = '#,##0'; ch.value_axis.tick_labels.number_format_is_linked = False
for ser, col in zip(ch.plots[0].series, (INK, AMBAR_OSC)):
    ser.format.line.color.rgb = col; ser.format.line.width = Pt(3); ser.smooth = False
    ser.marker.format.fill.solid(); ser.marker.format.fill.fore_color.rgb = col; ser.marker.format.line.color.rgb = col; ser.marker.size = 5
texto(s, 0.7, 6.85, 8.0, 0.3, "Hora del día · viajes promedio por hora", 12, False, GRIS)
stat(s, 9.0, 1.6, 3.6, "18 h", "máximo en días de semana: 6.941 viajes por hora")
stat(s, 9.0, 3.7, 3.6, "−1 % / −8 %", "viajes con lluvia: día de semana / fin de semana")
numero(s, 7)

# ---------- 8 Seguridad ----------
s = nueva("""[11:00 - 13:00] Etapa 3: seguridad. Aplicamos el principio de mínimo privilegio: nadie tiene permisos por defecto y cada usuario recibe solo lo que necesita.
Creamos tres usuarios. El analista solo puede leer. El usuario del proceso ETL puede insertar y modificar datos, pero no borrar tablas ni tocar la auditoría. Y el usuario externo solo ve una vista anonimizada, sin identificador del viaje, con la hora y la distancia redondeadas y el barrio en vez de la zona exacta. Probamos cada permiso y cada negación, y todas dieron lo esperado.
La parte más didáctica fue la inyección SQL. Con una consulta que pega el texto del usuario, la entrada ' OR '1'='1 devolvió las 265 zonas en vez de una, y otra entrada reveló los nombres de las tablas de la base. Con la consulta parametrizada de SQLAlchemy, las mismas entradas devolvieron cero filas.
Una aclaración honesta: los datos de la TLC no traen datos personales, así que la anonimización es una buena práctica demostrada, no una necesidad.""")
titulo(s, "Seguridad: mínimo privilegio e inyección SQL")
caja(s, 0.7, 1.6, 6.2, 5.2)
texto(s, 1.0, 1.8, 5.6, 0.5, "Tres usuarios, tres niveles de acceso", 18, True)
filas = [("usuario_analista", "Solo lectura"), ("usuario_etl", "Carga datos; no borra tablas ni la auditoría"), ("usuario_externo", "Solo una vista anonimizada")]
for i, (u, d) in enumerate(filas):
    y = 2.6 + i * 1.3
    texto(s, 1.0, y, 5.6, 0.4, u, 16, True, AMBAR_OSC); texto(s, 1.0, y + 0.4, 5.6, 0.7, d, 15, False, GRIS)
caja(s, 7.2, 1.6, 5.4, 2.45, INK)
texto(s, 7.5, 1.8, 4.8, 0.4, "Consulta vulnerable", 16, True, AMBAR)
texto(s, 7.5, 2.3, 4.8, 0.9, "265", 44, True, BLANCO); texto(s, 9.3, 2.5, 3.1, 0.9, "filas devueltas con la entrada ' OR '1'='1", 14, False, RGBColor(0xD1, 0xD5, 0xDB))
caja(s, 7.2, 4.35, 5.4, 2.45, AMBAR)
texto(s, 7.5, 4.55, 4.8, 0.4, "Consulta parametrizada", 16, True, INK)
texto(s, 7.5, 5.05, 4.8, 0.9, "0", 44, True, INK); texto(s, 9.3, 5.25, 3.1, 0.9, "filas con las mismas entradas maliciosas", 14, False, INK)
numero(s, 8)

# ---------- 9 Gobernanza ----------
s = nueva("""[13:00 - 14:30] Además de los permisos, aplicamos gobernanza de datos. Tres ideas.
Primero, trazabilidad: la tabla etl_registro anota de qué fuente vino cada carga, cuántas filas se leyeron, descartaron y cargaron.
Segundo, auditoría: un trigger registra quién modificó o borró una zona, cuándo, y cómo era antes y después. Lo probamos con una modificación que luego deshicimos.
Tercero, respaldo y recuperación. Hicimos un respaldo con pg_dump de 66 megabytes, que tardó 14 segundos, y lo restauramos en una base distinta. Comparamos los conteos de las 8 tablas, la suma de los totales y el rango de fechas, y todo coincidió: el respaldo es válido. Esa es la diferencia entre tener un respaldo y saber que funciona.
Como limitaciones: el respaldo está en el mismo disco, así que debería copiarse fuera del equipo; y la auditoría cubre solo la tabla de zonas.""")
titulo(s, "Gobernanza: trazabilidad, auditoría y respaldo")
items = [("Trazabilidad", "etl_registro anota fuente, filas leídas, descartadas y cargadas en cada carga."),
         ("Auditoría", "Un trigger guarda quién cambió una zona, cuándo y cómo era antes y después."),
         ("Respaldo validado", "pg_dump de 66 MB restaurado en otra base: las 8 tablas, los totales y las fechas coinciden.")]
for i, (a, b) in enumerate(items):
    x = 0.7 + i * 4.1
    caja(s, x, 1.9, 3.8, 3.4)
    c = caja(s, x + 0.3, 2.2, 0.7, 0.7, AMBAR, MSO_SHAPE.OVAL); texto(s, x + 0.3, 2.2, 0.7, 0.7, str(i + 1), 22, True, INK, PP_ALIGN.CENTER, MSO_ANCHOR.MIDDLE)
    texto(s, x + 0.3, 3.15, 3.2, 0.5, a, 22, True); texto(s, x + 0.3, 3.75, 3.2, 1.5, b, 15, False, GRIS)
texto(s, 0.7, 5.8, 11.9, 0.9, "Limitaciones declaradas: el respaldo está en el mismo disco y la auditoría cubre solo la tabla zona.", 16, False, GRIS)
numero(s, 9)

# ---------- 10 Python ----------
s = nueva("""[14:30 - 16:00] Etapa 5: implementación en Python con SQLAlchemy y Pandas. El script se conecta como el usuario del ETL, es decir, con privilegios limitados, y todo lo que escribe se deshace al final.
Con SQLAlchemy Core armamos consultas con select, join, filtros y funciones, y los valores viajan como parámetros. Con el ORM mapeamos las tablas a clases, y desde un viaje llegamos a su zona sin escribir JOIN. Con Pandas, read_sql trae el resultado de una consulta como tabla y to_sql escribe un DataFrame en la base.
Un detalle que confirma el diseño de seguridad: al intentar crear una tabla temporal con to_sql, PostgreSQL respondió permiso denegado, porque ese usuario no puede crear tablas. Lo cambiamos para agregar filas a una tabla existente.
Probamos también el manejo de errores: una clave duplicada lanzó IntegrityError y la sesión deshizo la operación.""")
titulo(s, "Python: SQLAlchemy (Core y ORM) y Pandas")
cols = [("Core", "select(zona.c.barrio, func.count())\n  .join(zona, viaje.c.pu_location_id\n        == zona.c.location_id)\n  .where(viaje.c.pickup_datetime\n         >= fecha)\n  .group_by(zona.c.barrio)", "Consultas con join, filtros y parámetros"),
        ("ORM", "class Viaje(Base):\n  __tablename__ = \"viaje\"\n  origen: Mapped[\"Zona\"] =\n      relationship(...)\n\nx.origen.zona  # sin JOIN", "Tablas como clases y relaciones"),
        ("Pandas", "df = pd.read_sql(\n    text(\"... WHERE z = :z\"),\n    eng, params={\"z\": 237})\n\nnuevo.to_sql(\"etl_registro\",\n    c, if_exists=\"append\")", "read_sql y to_sql sobre la base")]
for i, (a, code, d) in enumerate(cols):
    x = 0.7 + i * 4.1
    texto(s, x, 1.6, 3.8, 0.5, a, 22, True, AMBAR_OSC)
    caja(s, x, 2.2, 3.8, 2.9, INK)
    texto(s, x + 0.2, 2.35, 3.4, 3.0, code.split("\n"), 12, False, RGBColor(0xF3, 0xF4, 0xF6), font="Consolas")
    texto(s, x, 5.4, 3.8, 0.9, d, 15, False, GRIS)
numero(s, 10)

# ---------- 11 Modelo ----------
s = nueva("""[16:00 - 18:30] Etapa 4: la modelación analítica. El problema es de regresión: predecir cuántos viajes habrá en cada zona en cada hora. Armamos una grilla de 257 zonas por 744 horas, con ceros cuando no hubo viajes. Entrenamos con los días 8 a 24 y evaluamos con los días 25 a 31, que el modelo no vio.
Usamos un gradient boosting de scikit-learn con pérdida de Poisson, adecuada para conteos. Las variables son la zona, la hora, el día de la semana, los viajes de la hora anterior y los de la misma hora de la semana pasada. Es decir, predice la próxima hora; no predice con días de anticipación.
Comparamos contra una línea base, el promedio histórico por zona, hora y día. El error medio absoluto de la línea base fue 2,78 viajes por zona y hora; el modelo sin clima, 2,56, un 8 % mejor. Y aquí el hallazgo honesto: agregar el clima no ayudó, el error subió a 2,72. Es consistente con el efecto pequeño que vimos en SQL, y con que el clima es un solo punto para toda la ciudad.
Un error de 2,56 parece bajo porque la mayoría de las zonas tienen pocos viajes. En las diez zonas de mayor demanda el error es de 23 viajes frente a un promedio real de 157 por hora, cerca del 15 %.""")
titulo(s, "Modelo: predecir la demanda de la próxima hora")
cd = CategoryChartData(); cd.categories = ["Línea base", "Modelo sin clima", "Modelo con clima"]
cd.add_series("Error medio absoluto", [2.78, 2.56, 2.72])
gf = s.shapes.add_chart(XL_CHART_TYPE.COLUMN_CLUSTERED, Inches(0.7), Inches(1.6), Inches(6.6), Inches(5.0), cd); ch = gf.chart
ch.has_legend = False; ch.has_title = True; ch.chart_title.text_frame.text = "Error medio absoluto (viajes por zona-hora; menor es mejor)"
ch.chart_title.text_frame.paragraphs[0].runs[0].font.size = Pt(13); ch.chart_title.text_frame.paragraphs[0].runs[0].font.bold = False
ch.value_axis.visible = False; ch.value_axis.has_major_gridlines = False; ch.value_axis.minimum_scale = 0; ch.value_axis.maximum_scale = 3.3
ch.category_axis.tick_labels.font.size = Pt(13)
pl = ch.plots[0]; pl.gap_width = 60; pl.has_data_labels = True; pl.data_labels.font.size = Pt(16); pl.data_labels.font.bold = True
pl.data_labels.number_format = '0.00'; pl.data_labels.number_format_is_linked = False; pl.data_labels.position = XL_LABEL_POSITION.OUTSIDE_END
ser = pl.series[0]
for i, col in enumerate((RGBColor(0x9C, 0xA3, 0xAF), AMBAR, RGBColor(0x9C, 0xA3, 0xAF))):
    pt = ser.points[i]; pt.format.fill.solid(); pt.format.fill.fore_color.rgb = col
stat(s, 7.7, 1.6, 4.9, "−8 %", "error frente a la línea base (2,56 frente a 2,78)")
stat(s, 7.7, 3.7, 4.9, "≈ 15 %", "error en las 10 zonas más demandadas (23 de 157 viajes por hora)")
texto(s, 7.7, 5.85, 4.9, 0.9, "Hallazgo honesto: agregar el clima no mejoró el modelo (2,72).", 15, True, AMBAR_OSC)
numero(s, 11)

# ---------- 12 Conclusiones ----------
s = nueva("""[18:30 - 20:00] Para cerrar. Construimos una solución completa y reproducible: tres fuentes integradas en una base PostgreSQL de 8 tablas, siete consultas SQL de negocio, seguridad con roles, auditoría y respaldo validado, un modelo predictivo y la implementación en Python. Todo se ejecutó sobre los datos reales.
Lo que aprendimos: la demanda se concentra en pocas zonas y horas, y con la demanda reciente se puede predecir la próxima hora con un error cercano al 15 % en las zonas principales. El clima, con un mes y una sola estación, no mejoró la predicción, y lo declaramos como hallazgo, no como fallo.
Las limitaciones: un solo mes de datos, el clima de un único punto, y solo taxis amarillos. Los códigos de los catálogos los verificamos con el diccionario de datos oficial de la TLC. Sobre el uso de los datos: la TLC no define una licencia explícita y no garantiza su exactitud.
Como siguiente paso, ampliar a doce meses, usar clima por zona, incluir los demás servicios de la TLC y automatizar la carga mensual.
Muchas gracias. Quedamos atentos a sus preguntas.""", True)
texto(s, 0.9, 0.7, 11.5, 0.9, "Conclusiones", 38, True, BLANCO, name="Titulo")
cc = [("Lo logrado", "8 tablas, 7 consultas, seguridad con respaldo validado, modelo e implementación en Python."),
      ("Lo aprendido", "La demanda se concentra en pocas zonas y horas; la próxima hora se predice con ~15 % de error en las zonas top."),
      ("Lo que falta", "Más meses, clima por zona, otros servicios de la TLC y carga mensual automática.")]
for i, (a, b) in enumerate(cc):
    x = 0.9 + i * 4.0
    caja(s, x, 2.1, 3.7, 3.4, RGBColor(0x2B, 0x31, 0x38))
    texto(s, x + 0.3, 2.4, 3.1, 0.5, a, 22, True, AMBAR); texto(s, x + 0.3, 3.1, 3.1, 2.2, b, 16, False, RGBColor(0xE5, 0xE7, 0xEB))
texto(s, 0.9, 5.9, 11.5, 0.5, "Limitaciones: un solo mes, clima de un único punto y solo taxis amarillos.", 15, False, RGBColor(0x9C, 0xA3, 0xAF))
texto(s, 0.9, 6.5, 11.5, 0.6, "Muchas gracias · ¿Preguntas?", 24, True, BLANCO)

prs.save("Presentacion_Trabajo_final.pptx"); print("ok")
