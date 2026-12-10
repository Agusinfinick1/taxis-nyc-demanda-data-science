from docx import Document
from docx.shared import Pt, Inches, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml.ns import qn
from docx.oxml import OxmlElement
import pandas as pd

VERDE = RGBColor(0x04, 0x80, 0x4A)
doc = Document()
sec = doc.sections[0]
sec.left_margin = sec.right_margin = Inches(1); sec.top_margin = sec.bottom_margin = Inches(0.9)
st = doc.styles["Normal"]; st.font.name = "Calibri"; st.font.size = Pt(11)
st.element.rPr.rFonts.set(qn("w:eastAsia"), "Calibri")
for n, s in (("Heading 1", 18), ("Heading 2", 14), ("Heading 3", 12)):
    h = doc.styles[n]; h.font.name = "Calibri"; h.font.size = Pt(s); h.font.bold = True
    h.font.color.rgb = RGBColor(0x0B, 0x0F, 0x0D) if n == "Heading 1" else VERDE
    h.element.rPr.rFonts.set(qn("w:eastAsia"), "Calibri")

def P(txt="", bold=False, italic=False, size=None, color=None, align=None, after=6):
    p = doc.add_paragraph(); r = p.add_run(txt); r.bold = bold; r.italic = italic
    if size: r.font.size = Pt(size)
    if color: r.font.color.rgb = color
    if align: p.alignment = align
    p.paragraph_format.space_after = Pt(after)
    return p

def B(txt):
    p = doc.add_paragraph(style="List Bullet"); p.add_run(txt); p.paragraph_format.space_after = Pt(2)

def PEND(txt):
    p = doc.add_paragraph(); r = p.add_run("[PENDIENTE] " + txt); r.italic = True; r.font.color.rgb = RGBColor(0xB3, 0x26, 0x1E)

def shade(cell, hexfill):
    tcPr = cell._tc.get_or_add_tcPr(); sh = OxmlElement("w:shd")
    sh.set(qn("w:val"), "clear"); sh.set(qn("w:color"), "auto"); sh.set(qn("w:fill"), hexfill); tcPr.append(sh)

def T(cabecera, filas, anchos=None):
    t = doc.add_table(rows=1, cols=len(cabecera)); t.style = "Table Grid"
    for i, c in enumerate(cabecera):
        cell = t.rows[0].cells[i]; cell.text = ""; r = cell.paragraphs[0].add_run(c); r.bold = True
        r.font.color.rgb = RGBColor(255, 255, 255); r.font.size = Pt(10); shade(cell, "04804A")
    for f in filas:
        cells = t.add_row().cells
        for i, v in enumerate(f):
            cells[i].text = ""; r = cells[i].paragraphs[0].add_run(str(v)); r.font.size = Pt(10)
    if anchos:
        for row in t.rows:
            for i, w in enumerate(anchos): row.cells[i].width = Inches(w)
    doc.add_paragraph().paragraph_format.space_after = Pt(4)

def IMG(ruta, ancho=6.0, pie=None):
    doc.add_picture(ruta, width=Inches(ancho)); doc.paragraphs[-1].alignment = WD_ALIGN_PARAGRAPH.CENTER
    if pie: P(pie, italic=True, size=9, color=RGBColor(0x5E, 0x6A, 0x64), align=WD_ALIGN_PARAGRAPH.CENTER)

# ---------------- Portada ----------------
P("BORRADOR DE TRABAJO", bold=True, size=10, color=VERDE)
P("Trabajo final: Fundamentos de data science", bold=True, size=24, after=2)
P("Predicción de la demanda de taxis amarillos de la Comisión de Taxis y Limusinas de Nueva York (TLC)", size=14, color=RGBColor(0x5E, 0x6A, 0x64), after=14)
P("Universidad Tecnológica Metropolitana · Sección 302 · Profesor Héctor Manuel Belmar Garrido", size=10)
P("Integrantes: [completar]", size=10)
P("Este documento reúne las partes que no dependen de la base de datos SQL: Etapa 1, calidad de datos, modelación de la base de datos y modelación analítica. Lo marcado como [PENDIENTE] falta por hacer o confirmar.", italic=True, size=10, after=10)

# ---------------- Etapa 1 ----------------
doc.add_heading("Etapa 1. Planteamiento de la problemática", 1)
doc.add_heading("1.1 Descripción de la institución y su problemática", 2)
P("La Comisión de Taxis y Limusinas de la ciudad de Nueva York (TLC) es una agencia pública, creada en 1971, responsable de dar licencias y regular los taxis amarillos (con medallón), los vehículos de alquiler (como limusinas y autos negros), las camionetas de transporte de cercanía y los vehículos de paratránsito. También licencia a los conductores, que deben pasar una verificación de antecedentes y completar capacitación.")
P("Como parte de su gestión, la TLC publica cada mes los registros de viajes de sus distintos servicios, con información de horario, zonas, distancia, tarifas y propinas.")
P("La problemática que aborda este proyecto es que la demanda de taxis varía de forma importante según la zona, la hora y el clima. Sin una forma de analizar y predecir esa variación, la planificación del servicio se apoya en intuición y no en evidencia. Este trabajo propone usar los datos públicos de la TLC para describir la demanda por zona y hora y construir un modelo que la prediga.")
P("Fuentes: TLC, «Acerca de la TLC» (nyc.gov/site/tlc/about/about-tlc.page) y «TLC Trip Record Data» (nyc.gov/site/tlc/about/tlc-trip-record-data.page).", italic=True, size=9)
PEND("Confirmar la redacción del primer párrafo contra la página «Acerca de la TLC» y reescribir con palabras propias.")
doc.add_heading("1.2 Justificación de la solución propuesta", 2)
P("La TLC publica millones de registros de viajes cada mes, pero un registro por viaje no dice por sí solo dónde y cuándo se concentra la demanda ni qué factores la mueven. Data Science permite convertir esos registros en conocimiento útil: SQL ordena los datos en una base relacional y responde preguntas como cuántos viajes hay por zona y hora; la integración y seguridad permiten combinar viajes, zonas y clima y asegurar que los datos sean confiables; y la modelación analítica permite predecir la demanda en vez de solo describir lo que ya pasó. El mismo método se puede repetir con meses nuevos, porque la TLC los publica de forma periódica.")
doc.add_heading("1.3 Objetivos del proyecto", 2)
P("Objetivo general: diseñar e implementar una solución de Data Science que integre datos de viajes de taxi de la TLC, de zonas y de clima para analizar y predecir la demanda de taxis por zona y hora.", bold=True)
for o in ["Integrar tres fuentes de datos (Parquet, CSV y API) en una base de datos relacional con al menos cuatro tablas relacionadas.",
          "Aplicar procesos de limpieza y control de calidad, tratando valores faltantes, duplicados e inconsistencias.",
          "Resolver al menos cinco consultas SQL que respondan las preguntas de negocio planteadas.",
          "Implementar protecciones básicas de seguridad: roles de acceso, consultas parametrizadas y respaldo.",
          "Desarrollar un modelo analítico de predicción de la demanda y evaluarlo con el error medio absoluto.",
          "Conectar todo desde Python con SQLAlchemy y Pandas, y presentar los resultados con visualizaciones."]: B(o)
doc.add_heading("1.4 Fuentes de datos", 2)
T(["Fuente", "Formato", "Contenido", "Uso"],
  [["Registros de viajes de taxi amarillo (TLC)", "Parquet", "2.964.624 viajes de enero de 2024, 19 columnas", "Tabla principal de viajes"],
   ["Tabla de zonas de taxi (TLC)", "CSV", "265 zonas con barrio y tipo de servicio", "Ubicar recogida y destino"],
   ["Clima histórico por hora (Open-Meteo)", "API (JSON)", "Temperatura, precipitación y viento por hora; 744 horas de enero de 2024", "Medir el efecto del clima"]],
  [1.9, 0.8, 2.3, 1.5])
P("Limitaciones: el clima es de un solo punto de la ciudad (centro de Nueva York), no de cada zona, y los datos de viajes traen valores inconsistentes que se tratan en la sección de calidad de datos.", size=10)
doc.add_heading("1.5 Preguntas de negocio e indicadores (KPI)", 2)
T(["Pregunta de negocio", "Indicador"],
  [["¿En qué zonas y horas se concentra la demanda?", "Viajes por zona y por hora"],
   ["¿Cuánto influye el clima en la cantidad de viajes?", "Variación de viajes entre horas con y sin lluvia"],
   ["¿Qué zonas tienen mayor y menor demanda?", "Viajes por zona y por barrio"],
   ["¿Cómo cambian la tarifa y la propina?", "Ingreso promedio por viaje y porcentaje de viajes con propina"],
   ["¿Qué tan bien se puede predecir la demanda?", "Error medio absoluto (MAE) del modelo"]],
  [3.6, 2.9])
doc.add_heading("1.6 Beneficios esperados", 2)
for o in ["Planificación basada en datos: identificar qué zonas y horarios concentran más viajes.",
          "Mejor comprensión del efecto del clima sobre la demanda.",
          "Una base de datos ordenada y reutilizable, que se puede actualizar con nuevos meses.",
          "Un modelo de referencia para estimar la demanda futura."]: B(o)
P("Los beneficios son para la TLC si usara esta solución. Es un proyecto académico con datos públicos; no afirmamos que la TLC la use.", italic=True, size=10)

# ---------------- Calidad ----------------
doc.add_heading("Etapa 3 (parcial). Calidad de datos", 1)
P("Se revisó el archivo de enero de 2024 con reglas simples de consistencia. Estos resultados se repetirán dentro del proceso ETL cuando exista la base de datos.")
cal = pd.read_csv("resultados/calidad_reglas.csv")
T(["Regla de calidad", "Casos", "% del total"], [[r.regla, f"{int(r.casos):,}".replace(",", "."), f"{r.porcentaje:.2f} %".replace(".", ",")] for r in cal.itertuples()], [3.8, 1.3, 1.4])
P("Hallazgos:")
B("No hay filas duplicadas.")
B("Los 140.162 viajes sin dato de pasajeros, tipo de tarifa y recargos son exactamente los mismos que tienen tipo de pago 0 (Flex Fare): todos los vacíos vienen del mismo tipo de registro.")
B("Se descartaron 96.903 viajes (3,27 %) por fecha fuera de enero de 2024, duración o distancia imposibles, tarifa menor o igual a cero o total sobre 500 dólares. Quedaron 2.867.721 viajes para el análisis.")
B("Los viajes sin dato de pasajeros no se descartaron, porque no afectan la demanda por zona y hora.")
B("La propina en efectivo casi nunca se registra: solo 128 de los 439.191 viajes pagados en efectivo (0,03 %) tienen propina mayor que 0. Por eso solo la propina con tarjeta es confiable.")
PEND("Los umbrales (5 horas, 100 millas, 500 dólares) son decisiones nuestras; justificarlos o ajustarlos.")
PEND("Tratamiento de seguridad, gobernanza y respaldo (Etapa 3) y su implementación en la base de datos.")

# ---------------- Etapa 4 BD ----------------
doc.add_heading("Etapa 4. Modelación", 1)
doc.add_heading("4.1 Modelación de la base de datos", 2)
doc.add_heading("Modelo conceptual", 3)
P("Una zona de la ciudad tiene muchos viajes, como punto de recogida y como destino. Cada viaje lo registra un proveedor de tecnología, se paga con un tipo de pago, se cobra con un tipo de tarifa y ocurre en una hora que tiene un clima asociado.")
doc.add_heading("Modelo lógico y diagrama entidad-relación", 3)
IMG("resultados/g0_diagrama_er.png", 6.2, "Figura 1. Diagrama entidad-relación.")
T(["Relación", "Cardinalidad", "Clave foránea"],
  [["proveedor → viaje", "1 : N", "viaje.vendor_id"], ["tipo_pago → viaje", "1 : N", "viaje.payment_type_id"],
   ["tipo_tarifa → viaje", "1 : N", "viaje.ratecode_id"], ["zona → viaje (recogida)", "1 : N", "viaje.pu_location_id"],
   ["zona → viaje (destino)", "1 : N", "viaje.do_location_id"], ["clima_hora → viaje", "1 : N", "viaje.hora_clima"]], [2.4, 1.2, 2.9])
doc.add_heading("Modelo físico", 3)
P("El modelo físico define los tipos de dato, las claves y las restricciones en el motor elegido.")
PEND("Escribir el CREATE TABLE definitivo cuando se elija el motor (PostgreSQL o SQLite).")
doc.add_heading("Normalización", 3)
P("Los datos originales vienen en una sola tabla ancha. Se normaliza hasta tercera forma normal: los códigos de proveedor, tipo de pago y tipo de tarifa pasan a tablas propias, para que su descripción no se repita en millones de filas; la información de zona (barrio, nombre, tipo de servicio) depende solo de la zona y por eso va en su tabla; y el clima depende solo de la hora, así que tiene su propia tabla. La columna hora_clima de viaje es derivada de la hora de inicio y se guarda de forma deliberada para poder declarar la relación con el clima.")
doc.add_heading("Diccionario de datos", 3)
dic = [
 ["viaje", "viaje_id", "entero (autonumérico)", "PK", "Identificador del viaje (se genera al cargar)"],
 ["viaje", "vendor_id", "entero", "FK", "Proveedor de tecnología que registró el viaje"],
 ["viaje", "pickup_datetime", "fecha y hora", "", "Inicio del viaje"],
 ["viaje", "dropoff_datetime", "fecha y hora", "", "Fin del viaje"],
 ["viaje", "pasajeros", "entero", "", "Número de pasajeros (puede ser nulo)"],
 ["viaje", "distancia_millas", "decimal", "", "Distancia recorrida según el taxímetro"],
 ["viaje", "ratecode_id", "entero", "FK", "Tipo de tarifa aplicada"],
 ["viaje", "pu_location_id", "entero", "FK", "Zona de recogida"],
 ["viaje", "do_location_id", "entero", "FK", "Zona de destino"],
 ["viaje", "payment_type_id", "entero", "FK", "Tipo de pago"],
 ["viaje", "tarifa, propina, peajes, total", "decimal", "", "Montos en dólares"],
 ["viaje", "hora_clima", "fecha y hora", "FK", "Hora de inicio redondeada, enlaza con clima_hora"],
 ["zona", "location_id", "entero", "PK", "Identificador de zona (1 a 265)"],
 ["zona", "barrio, zona, tipo_servicio", "texto", "", "Barrio, nombre de la zona y tipo de servicio"],
 ["proveedor", "vendor_id / nombre", "entero / texto", "PK / ", "Código y nombre del proveedor"],
 ["tipo_pago", "payment_type_id / descripcion", "entero / texto", "PK / ", "Código y descripción del pago"],
 ["tipo_tarifa", "ratecode_id / descripcion", "entero / texto", "PK / ", "Código y descripción de la tarifa"],
 ["clima_hora", "fecha_hora", "fecha y hora", "PK", "Hora del registro de clima"],
 ["clima_hora", "temperatura_c, precipitacion_mm, viento_kmh", "decimal", "", "Temperatura (°C), lluvia (mm) y viento (km/h)"],
]
T(["Tabla", "Columna", "Tipo", "Clave", "Descripción"], dic, [0.9, 1.7, 1.2, 0.5, 2.2])
PEND("Las descripciones de los códigos de proveedor, pago y tarifa deben salir del diccionario de datos oficial de la TLC. Códigos que aparecen en los datos y no pude confirmar: pago 0, tarifa 99 y proveedor 6.")

# ---------------- Analitica ----------------
doc.add_heading("4.2 Modelación analítica", 2)
doc.add_heading("Análisis exploratorio y descriptivo", 3)
P("Se trabajó con los 2.867.721 viajes limpios de enero de 2024.")
B("La demanda está muy concentrada: diez zonas reúnen el 39,7 % de los viajes. Las primeras son Midtown Center (140.065 viajes), Upper East Side South (140.059) y el aeropuerto JFK (138.270).")
B("Manhattan concentra casi el 90 % de las recogidas (2.571.785 viajes), seguido de Queens (257.536), donde están los aeropuertos. Brooklyn, el Bronx y Staten Island tienen muy pocos.")
B("La demanda sigue un patrón diario claro y distinto entre días de semana y fines de semana (Figura 2).")
B("El 78 % de los viajes tiene propina; con tarjeta, la propina promedio es de 4,16 dólares. La tarifa promedio es de 18,49 dólares y el total promedio de 27,33.")
IMG("resultados/g1_demanda_por_hora.png", 5.6, "Figura 2. Viajes por hora del día.")
IMG("resultados/g2_top_zonas.png", 5.6, "Figura 3. Las diez zonas con más viajes.")
doc.add_heading("Análisis diagnóstico: ¿influye el clima?", 3)
P("Llovió en 179 de las 744 horas del mes. En días de semana el promedio de viajes por hora fue de 3.878 sin lluvia y 3.826 con lluvia (1 % menos). En fines de semana fue de 3.910 sin lluvia y 3.609 con lluvia (8 % menos). La correlación con la temperatura es de 0,27 y con la precipitación de -0,06. Es decir, en este mes el efecto del clima es pequeño: algo más de demanda con temperaturas más altas y una caída leve con lluvia, más visible en fin de semana.")
P("Con un solo mes y pocas horas de lluvia, estos resultados no permiten concluir un efecto general del clima.", italic=True, size=10)
doc.add_heading("Modelo seleccionado y evaluación", 3)
P("Problema: regresión. Se predice el número de viajes que habrá en cada zona en cada hora. Se arma una grilla de zona por hora (257 zonas por 744 horas, con ceros cuando no hubo viajes). Se entrena con los días 8 a 24 del mes y se evalúa con los días 25 a 31, que el modelo no vio. El modelo es un gradient boosting de la biblioteca scikit-learn con pérdida de Poisson, adecuada para conteos. Usa como variables la zona, la hora, el día de la semana, los viajes de la hora anterior y los de la misma hora de la semana anterior. Es decir, el modelo predice la demanda de la próxima hora conociendo la de la hora anterior y la de la semana pasada; no predice con días de anticipación.")
T(["Modelo", "Error medio absoluto (viajes por zona-hora)"],
  [["Línea base: promedio histórico de la zona, la hora y el día de la semana", "2,78"],
   ["Modelo sin clima", "2,56"], ["Modelo con clima", "2,72"]], [4.3, 2.2])
IMG("resultados/g3_modelos.png", 5.2, "Figura 4. Error de cada modelo en la última semana.")
IMG("resultados/g4_real_vs_predicho.png", 5.6, "Figura 5. Demanda real y predicha en la zona de mayor demanda.")
P("Interpretación:")
B("El modelo sin clima mejora un 8 % el error de la línea base (2,56 frente a 2,78).")
B("Agregar el clima no mejoró el modelo: el error subió a 2,72. Esto es consistente con el efecto pequeño que vimos en el análisis diagnóstico, y con que el clima es un único valor para toda la ciudad. Es un resultado honesto, no un fallo: se declara como hallazgo.")
B("El error promedio de 2,56 viajes parece bajo porque la mayoría de las zonas tienen pocos o ningún viaje por hora (la mediana real es 0). En las diez zonas de mayor demanda, el error es de 23,2 viajes frente a un promedio real de 157,4 por hora, un 15 % aproximadamente. Esa es la medida más útil para planificar.")
doc.add_heading("Limitaciones", 3)
for o in ["Un solo mes de datos: no se captura estacionalidad anual ni feriados.",
          "El clima es de un solo punto de la ciudad.",
          "No se tiene la cantidad de taxis disponibles, así que se mide demanda y no cobertura.",
          "Solo taxis amarillos; no incluye aplicaciones de transporte."]: B(o)

# ---------------- Pendientes ----------------
doc.add_heading("Pendientes", 1)
T(["Qué falta", "Depende de"],
  [["Etapa 2: crear la base de datos y escribir al menos 5 consultas SQL", "Elegir el motor (PostgreSQL o SQLite)"],
   ["Etapa 3: usuarios, roles, consultas parametrizadas, respaldo y ETL en la base", "Etapa 2"],
   ["Etapa 5: SQLAlchemy y Pandas conectados a la base", "Etapa 2"],
   ["Confirmar descripciones de códigos con el diccionario oficial", "Abrir el PDF oficial"],
   ["Portada, índice, introducción, conclusiones y referencias", "Cerrar las demás etapas"],
   ["Presentación oral de 20 minutos", "Informe terminado"]], [4.3, 2.2])
doc.save("Trabajo_final_borrador_Etapas_1_y_4.docx"); print("ok")
