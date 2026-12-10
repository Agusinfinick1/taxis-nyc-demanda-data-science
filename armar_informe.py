"""Arma el informe completo (Word). Reutiliza los textos de Etapa 1 y Etapa 4 de armar_word.py."""
import re
src = open("armar_word.py", encoding="utf-8").read()
cab, resto = src.split("# ---------------- Portada ----------------")
exec(cab)

from docx.enum.text import WD_BREAK

GRIS = RGBColor(0x5E, 0x6A, 0x64)

def CODE(txt, size=8):
    for linea in txt.strip("\n").split("\n"):
        p = doc.add_paragraph(); r = p.add_run(linea if linea else " "); r.font.name = "Consolas"; r.font.size = Pt(size)
        r._element.rPr.rFonts.set(qn("w:eastAsia"), "Consolas")
        p.paragraph_format.space_after = Pt(0); p.paragraph_format.left_indent = Inches(0.1)
        pPr = p._p.get_or_add_pPr(); sh = OxmlElement("w:shd")
        sh.set(qn("w:val"), "clear"); sh.set(qn("w:color"), "auto"); sh.set(qn("w:fill"), "F2F4F3"); pPr.append(sh)
    doc.add_paragraph().paragraph_format.space_after = Pt(2)

_PB = [False]
def salto():
    _PB[0] = True
_add_heading = doc.add_heading
def _heading(txt, level=1):
    h = _add_heading(txt, level)
    if _PB[0] and level == 1:
        h.paragraph_format.page_break_before = True
    if level == 1: _PB[0] = False
    return h
doc.add_heading = _heading

def campo(par, instr):
    for t, txt in (("begin", None), (None, instr), ("separate", None), ("end", None)):
        r = par.add_run()
        if t:
            f = OxmlElement("w:fldChar"); f.set(qn("w:fldCharType"), t); r._r.append(f)
        else:
            it = OxmlElement("w:instrText"); it.set(qn("xml:space"), "preserve"); it.text = txt; r._r.append(it)


import re as _re
_AC = [("Duracion","Duración"),("dolares","dólares"),("Sin dato de pasajeros","Sin dato de pasajeros"),("tener mas taxis","tener más taxis"),("mas demand","más demand"),("Dia de","Día de"),("dia, en dias","día, en días"),("del dia","del día"),("segun","según"),("ningun","ningún"),
       ("esta concentrada","está concentrada"),("cuanto cambia","cuánto cambia"),("Indice","Índice"),("indice","índice"),("credito","crédito"),("codigo","código"),
       ("Tarifa y propina segun","Tarifa y propina según"),("mas dem","más dem"),("(mas ","(más "),("mas ingreso","más ingreso"),("deja mas","deja más"),("Muestra cuanto","Muestra cuánto"),
       ("mas alla","más allá"),("Permite comparar","Permite comparar"),("revisar cobertura y calidad","revisar cobertura y calidad"),("esta concentrada","está concentrada"),
       ("tres zonas mas","tres zonas más"),("mayor ingreso por viaje que","mayor ingreso por viaje que"),("para decidir en que zonas","para decidir en qué zonas"),("que datos son","qué datos son"),
       ("cuando conviene","cuándo conviene"),("Muestra el patron","Muestra el patrón"),("patron","patrón"),("Identifica zonas donde cada viaje deja mas","Identifica zonas donde cada viaje deja más"),
       ("sirve para revisar","sirve para revisar"),("Dice donde","Dice dónde"),("Responde la pregunta","Responde la pregunta"),("el clima","el clima"),("Detecta zonas sin demanda","Detecta zonas sin demanda"),("registrada","registrada"),("transacciones","transacciones")]
def acc(t):
    for a, b in _AC: t = t.replace(a, b)
    return t

def fmt(n):
    return f"{int(n):,}".replace(",", ".")

# pie de pagina con numero
fp = sec.footer.paragraphs[0]; fp.alignment = WD_ALIGN_PARAGRAPH.CENTER
campo(fp, "PAGE")

# ---------------- Portada ----------------
doc.add_picture("recursos/utem.png", width=Inches(3.6)); doc.paragraphs[-1].alignment = WD_ALIGN_PARAGRAPH.LEFT
for _ in range(3): P("")
P("TRABAJO FINAL · FUNDAMENTOS DE DATA SCIENCE", bold=True, size=11, color=VERDE)
P("Predicción de la demanda de taxis amarillos de Nueva York", bold=True, size=26, after=4)
P("Diseño e implementación de una solución de Data Science con datos de la Comisión de Taxis y Limusinas (TLC)", size=14, color=GRIS, after=30)
P("Universidad Tecnológica Metropolitana", size=12, after=2)
P("Fundamentos de Data Science · Sección 302", size=12, after=2)
P("Profesor: Héctor Manuel Belmar Garrido", size=12, after=20)
P("Integrantes:", size=12, after=2)
for n_ in ("Agustín Zúñiga", "Bastián Alarcón", "Illam de las Riberas", "Daniel Tapia"): P(n_, size=12, after=0)
P("", after=6)
P("Fecha de entrega: [completar]", size=12)
salto()

# ---------------- Indice ----------------
_ip = P("Índice", bold=True, size=18, after=8); _ip.paragraph_format.page_break_before = True
for n_ in ("TOC 1", "TOC 2"):
    try: stl = doc.styles[n_]
    except KeyError: stl = doc.styles.add_style(n_, 1)
    stl.paragraph_format.space_after = Pt(0 if n_ == "TOC 2" else 2); stl.font.size = Pt(10)
campo(doc.add_paragraph(), 'TOC \\o "1-1" \\h \\z \\u')
salto()

# ---------------- Introduccion ----------------
doc.add_heading("Introducción y objetivos", 1)
P("Las ciudades grandes generan datos todos los días, pero un dato guardado no es todavía conocimiento. Este trabajo parte de una pregunta concreta: ¿dónde y a qué hora se necesitan taxis en Nueva York, y qué tan bien se puede anticipar esa demanda? Para responderla usamos los registros públicos de viajes de taxi amarillo que publica la Comisión de Taxis y Limusinas de la ciudad (TLC), junto con una tabla oficial de zonas y datos históricos de clima.")
P("El proyecto recorre el ciclo completo de una solución de Data Science en cinco etapas: planteamiento del problema, consultas en SQL, seguridad e integración de datos, modelación (de la base de datos y analítica) e implementación en Python con SQLAlchemy y Pandas. Todo el trabajo se ejecutó de verdad sobre una base PostgreSQL con 2.867.721 viajes de enero de 2024, y los números que aparecen en este informe salen de esa base.")
P("Objetivo general: diseñar e implementar una solución de Data Science que integre datos de viajes de taxi, de zonas y de clima para analizar y predecir la demanda de taxis por zona y hora. Los objetivos específicos están en la sección 1.3.", bold=True)
P("Cumplimiento de los mínimos del enunciado:", bold=True)
T(["Requisito", "Lo que hicimos"],
  [["Al menos 4 tablas relacionadas", "6 tablas de datos con claves foráneas, más 2 de control (etl_registro y auditoria_zona)"],
   ["Al menos 2 fuentes de datos", "3 fuentes: Parquet (viajes), CSV (zonas) y API (clima)"],
   ["Al menos 5 consultas SQL", "7 consultas de negocio y 6 bloques con otros comandos (filtros, vista, índice, DDL, DML, transacciones)"],
   ["Seguridad e integración", "Roles con mínimo privilegio, vista anonimizada, auditoría, prueba de inyección SQL, respaldo restaurado y validado"],
   ["Python y SQLAlchemy", "Scripts con Core, ORM y Pandas (read_sql y to_sql)"]], [2.4, 4.1])
salto()

# ---------------- Etapa 1 ----------------
etapa1 = resto.split("# ---------------- Etapa 1 ----------------")[1].split("# ---------------- Calidad ----------------")[0]
etapa1 = "\n".join(l for l in etapa1.split("\n") if not l.lstrip().startswith("PEND("))
exec(etapa1)
salto()

# ---------------- Etapa 2 ----------------
doc.add_heading("Etapa 2. Consultas en SQL", 1)
doc.add_heading("2.1 La base de datos", 2)
P("Se eligió PostgreSQL 17 porque es un motor relacional completo, gratuito, y soporta las funciones que pide el enunciado: ventanas, CTE, vistas, triggers, roles y respaldos. La base se llama taxis_tlc y pesa 470 MB. El esquema (archivo sql/01_esquema.sql) se puede ejecutar varias veces, porque primero elimina las tablas si existen.")
T(["Tabla", "Filas", "Contenido"],
  [["viaje", "2.867.721", "Un registro por viaje de taxi amarillo (tabla principal)"],
   ["zona", "265", "Zonas de taxi de la ciudad, con barrio y tipo de servicio"],
   ["clima_hora", "744", "Clima de cada hora de enero de 2024"],
   ["proveedor, tipo_pago, tipo_tarifa", "3, 5 y 7", "Catálogos de códigos"],
   ["etl_registro", "6", "Trazabilidad de cada carga"],
   ["auditoria_zona", "0", "Cambios sobre zonas (se llena sola con un trigger)"]], [2.3, 1.0, 3.2])
P("Los viajes se cargaron con el comando COPY de PostgreSQL, que es mucho más rápido que insertar fila por fila. De 2.964.624 registros leídos del archivo, 2.867.721 pasaron las reglas de calidad y 96.903 se descartaron (se explican en la sección 3.1).")

doc.add_heading("2.2 Consultas de negocio", 2)
P("Se escribieron siete consultas que responden las preguntas de la Etapa 1. Cada una usa un conjunto distinto de herramientas de SQL, que se detalla en la tabla siguiente. El código completo está en sql/02_consultas.sql.")
T(["Consulta", "Herramientas de SQL"],
  [["Q1 Zonas con más demanda", "INNER JOIN, GROUP BY, función de ventana SUM() OVER, ORDER BY, LIMIT"],
   ["Q2 Demanda por hora del día", "CTE (WITH), EXTRACT, CASE, AVG"],
   ["Q3 Efecto de la lluvia", "CTE, LEFT JOIN, COALESCE, CASE"],
   ["Q4 Tres zonas top por barrio", "CTE, RANK() OVER (PARTITION BY ...)"],
   ["Q5 Propina según tipo de pago", "INNER JOIN, HAVING, NULLIF, CASE"],
   ["Q6 Zonas de mayor ingreso", "Subconsulta, HAVING"],
   ["Q7 Zonas sin viajes", "RIGHT JOIN, HAVING COUNT = 0"]], [2.4, 4.1])

consultas = open("sql/02_consultas.sql", encoding="utf-8").read().split("-- @Q")[1:]
consultas = [b for b in consultas if b[0].isdigit()]
resumen_q = {
 "Q1": "Diez zonas reúnen cerca del 40 % de los viajes. Tres de ellas (Midtown Center, Upper East Side South y JFK) superan los 138.000 viajes cada una. JFK destaca por su total promedio de 80,77 dólares, muy por encima de las demás.",
 "Q2": "En días de semana la demanda sube desde las 6 de la mañana y alcanza su máximo a las 18 horas (6.941 viajes por hora en promedio). En fin de semana el máximo es a las 16 horas y la madrugada es mucho más activa que en días de semana.",
 "Q3": "Con lluvia hay algo menos de viajes por hora: 1 % menos en días de semana y 8 % menos en fin de semana. Pero las horas con lluvia son también más cálidas, así que el efecto está mezclado con la temperatura.",
 "Q4": "En Manhattan las tres zonas top tienen cada una un 5 % del barrio: la demanda está repartida. En Queens es al revés: JFK y LaGuardia concentran el 88 % de las recogidas del barrio.",
 "Q5": "Los viajes Flex Fare (tipo de pago 0) tienen propina en el 41,5 %. Con tarjeta, el 95,3 % de los viajes tiene propina (22,6 % de la tarifa). En efectivo la propina registrada es 0: no significa que no se deje, sino que el taxímetro no la registra. Solo la propina con tarjeta es confiable.",
 "Q6": "Los aeropuertos y las zonas cercanas de Queens dejan el mayor ingreso por viaje: JFK 80,77 dólares y LaGuardia 66,35, contra 27,33 de promedio general.",
 "Q7": "Hay 8 zonas sin ningún viaje de recogida; 6 son de Staten Island, más dos zonas de islas turísticas de Manhattan. Es esperable: son zonas periféricas o sin acceso en taxi.",
}
for bloque in consultas:
    cab_q, codigo = bloque.split("\n", 1)
    q, resto_cab = cab_q.split(":", 1); nombre, util = [x.strip() for x in resto_cab.split("|", 1)]
    q = "Q" + q.strip()
    doc.add_heading(f"{q}. {acc(nombre)}", 3)
    P("Utilidad: " + acc(util), italic=True, size=10)
    CODE(codigo.strip())
    df = pd.read_csv(f"resultados/consultas/{q}.csv", encoding="utf-8-sig", keep_default_na=False)
    if q == "Q2":
        pv = df.pivot(index="hora_del_dia", columns="tipo_dia", values="viajes_promedio_por_hora").reset_index()
        filas = [[int(r.hora_del_dia), fmt(r["Dia de semana"]), fmt(r["Fin de semana"])] for _, r in pv.iterrows() if int(r.hora_del_dia) % 3 == 0]
        T(["Hora", "Día de semana", "Fin de semana"], filas, [1.0, 2.0, 2.0])
        P("Se muestra una de cada tres horas; la consulta devuelve las 48 combinaciones.", size=9, italic=True, color=GRIS)
    else:
        cols = list(df.columns)
        def f(v):
            if hasattr(v, "item"): v = v.item()
            if isinstance(v, float):
                return (f"{v:,.2f}").replace(",", "X").replace(".", ",").replace("X", ".") if v != int(v) else fmt(v)
            return fmt(v) if isinstance(v, (int,)) and abs(v) > 9999 else str(v)
        T(cols, [[acc(f(v)) for v in row] for row in df.head(10).itertuples(index=False)])
    P("Lectura: " + resumen_q[q])

doc.add_heading("2.3 Otros comandos de SQL", 2)
P("El enunciado también pide otros elementos del lenguaje. Se probaron todos en el archivo sql/03_comandos.sql, ejecutado con ejecutar_comandos.py:")
comandos = open("sql/03_comandos.sql", encoding="utf-8").read().split("-- @C")[1:]
comandos = [b for b in comandos if b[0].isdigit()]
EXPL = {
 "C1": "Filtros con DISTINCT, LIKE, IN, BETWEEN, AND, OR, NOT y ORDER BY.",
 "C2": "COALESCE reemplaza los pasajeros nulos por «sin dato»; NULLIF evita dividir por cero al calcular la velocidad promedio.",
 "C3": "Una vista guarda la demanda por zona y hora, ya unida con el clima, para reutilizarla sin repetir el JOIN.",
 "C4": "Un índice sobre zona y hora acelera las consultas por zona y rango de fechas. Con EXPLAIN ANALYZE se comprobó que PostgreSQL lo usa. Medida repetida 9 veces: mediana de 215 ms sin índice y 40 ms con índice, unas 5,4 veces más rápido.",
 "C5": "DDL y DML sobre una tabla de prueba (CREATE, ALTER, INSERT, UPDATE, DELETE, DROP), que se elimina al final.",
 "C6": "Transacciones: el ROLLBACK deshace el borrado de la tabla de prueba y el COMMIT confirma una modificación.",
}
for bloque in comandos:
    cab_c, codigo = bloque.split("\n", 1)
    c = "C" + cab_c.split(":", 1)[0].strip()
    doc.add_heading(f"{c}. {acc(cab_c.split(':', 1)[1].strip())}", 3)
    P(EXPL[c])
    CODE("\n".join(l for l in codigo.strip().split("\n") if not l.startswith("--")), 7.5)
salto()

# ---------------- Etapa 3 ----------------
doc.add_heading("Etapa 3. Seguridad e integración", 1)
doc.add_heading("3.1 Integración de fuentes y proceso ETL", 2)
P("La integración de las tres fuentes la hace el script cargar_datos.py, que sigue el proceso extraer, transformar y cargar:")
for o in ["Extraer: lee el archivo Parquet de viajes, el CSV de zonas y consulta la API de Open-Meteo para el clima de enero de 2024 en el centro de Nueva York.",
          "Transformar: aplica las reglas de calidad, renombra las columnas a nombres claros y asocia a cada viaje la hora de clima correspondiente (hora de inicio redondeada).",
          "Cargar: inserta los catálogos y las tablas pequeñas con Pandas y los 2,8 millones de viajes con COPY. El script se puede volver a ejecutar sin duplicar datos, porque recrea el esquema."]: B(o)
P("Cada carga queda registrada en la tabla etl_registro, que es la trazabilidad del proceso:")
T(["Fuente", "Leídas", "Descartadas", "Cargadas"],
  [["Viajes (Parquet)", "2.964.624", "96.903", "2.867.721"], ["Zonas (CSV)", "265", "0", "265"],
   ["Clima (API Open-Meteo)", "744", "0", "744"], ["Catálogos (3 tablas)", "15", "0", "15"]], [3.0, 1.2, 1.2, 1.1])
doc.add_heading("Calidad de datos", 3)
P("Antes de cargar se revisó el archivo con reglas simples de consistencia:")
cal = pd.read_csv("resultados/calidad_reglas.csv")
T(["Regla de calidad", "Casos", "% del total"], [[acc(r.regla), fmt(r.casos), f"{r.porcentaje:.2f} %".replace(".", ",")] for r in cal.itertuples()], [3.8, 1.3, 1.4])
for o in ["No hay filas duplicadas y todas las zonas de los viajes existen en la tabla de zonas (integridad referencial).",
          "Los 140.162 viajes sin dato de pasajeros, tipo de tarifa y recargos son exactamente los que tienen tipo de pago 0 (viajes «Flex Fare», según el diccionario oficial): todos los vacíos vienen del mismo tipo de registro. No se descartaron, porque no afectan la demanda por zona y hora; se tratan con COALESCE al consultar.",
          "Se descartaron 96.903 viajes (3,27 %) por tener fecha fuera de enero de 2024, duración de 0 o de más de 5 horas, distancia de 0 o de más de 100 millas, tarifa menor o igual a cero, total sobre 500 dólares o propina negativa. Los umbrales de 5 horas, 100 millas y 500 dólares son decisiones nuestras: se eligieron para cortar valores imposibles sin tocar viajes largos legítimos, pero son ajustables.",
          "La propina en efectivo casi nunca se registra: solo 128 de los 439.191 viajes en efectivo del archivo original (0,03 %) la tienen.",
          "En el archivo de zonas, los códigos 264 y 265 traen el texto «N/A» como barrio. Pandas lo convertía en vacío; se corrigió para conservar el texto tal como viene en la fuente."]: B(o)
P("Las descripciones de los catálogos salen del diccionario de datos oficial de la TLC (versión del 5 de noviembre de 2026): proveedor 1 = Creative Mobile Technologies, 2 = Curb Mobility y 6 = Myle Technologies; tipo de pago 0 = Flex Fare; tarifa 99 = nulo o desconocido. En una primera carga el proveedor 2 figuraba como «VeriFone» y los códigos 0, 99 y 6 como «sin confirmar»; se corrigieron al verificar el diccionario. El mismo diccionario confirma que la propina se registra automáticamente solo con tarjeta y que las propinas en efectivo no se incluyen.", italic=True)

doc.add_heading("3.2 Seguridad: usuarios, roles y privilegios", 2)
P("Se aplicó el principio de mínimo privilegio: nadie recibe permisos por defecto (REVOKE a PUBLIC) y cada usuario recibe solo lo que necesita. Los permisos están en sql/04_seguridad.sql y los usuarios los crea seguridad_configurar.py.")
T(["Usuario (rol)", "Puede", "No puede"],
  [["usuario_analista (rol_lectura)", "Leer todas las tablas", "Insertar, modificar, borrar ni crear tablas"],
   ["usuario_etl (rol_etl)", "Leer, insertar, modificar y borrar datos", "Borrar tablas ni tocar la auditoría"],
   ["usuario_externo (rol_externo)", "Leer solo dos vistas", "Leer viaje ni zona directamente"]], [2.2, 2.2, 2.1])
P("Cada permiso y cada negación se probó con seguridad_demo.py y todas dieron el resultado esperado. Un ejemplo útil apareció en la Etapa 5: al intentar crear una tabla temporal con usuario_etl, PostgreSQL respondió «permiso denegado al esquema public», que es justamente lo que se quería.")
P("Las contraseñas se generaron al azar y viven en un archivo .env que no se sube a ningún repositorio; el código nunca las escribe.")
doc.add_heading("Protección de datos: vista anonimizada", 3)
P("La vista v_viaje_anonimizada es lo único de los viajes que puede ver usuario_externo. No incluye el identificador del viaje, redondea la hora a la hora completa, muestra el barrio en lugar de la zona exacta y redondea la distancia.")
P("Una aclaración honesta: los datos de la TLC no traen identificadores de pasajero ni de conductor, así que no hay datos personales reales que proteger. La vista es una buena práctica demostrada, no una necesidad. En zonas con muy pocos viajes un registro aislado podría ser reconocible, y no aplicamos técnicas formales de anonimización.", italic=True)

doc.add_heading("3.3 Seguridad en SQL: inyección", 2)
P("La inyección SQL ocurre cuando una aplicación arma la consulta pegando el texto que escribe el usuario. Se probó con una consulta de búsqueda de zonas, con usuario_analista (solo lectura):")
T(["Versión", "Entrada maliciosa", "Resultado"],
  [["Vulnerable (texto pegado)", "' OR '1'='1", "Devuelve las 265 zonas en vez de una"],
   ["Vulnerable (texto pegado)", "UNION con information_schema", "Revela los nombres de las tablas de la base (8)"],
   ["Parametrizada (text() con :zona)", "Las mismas dos entradas", "0 filas: el texto se trata como dato, no como código"]], [2.1, 2.1, 2.3])
CODE("""# Vulnerable: la entrada se pega dentro del texto de la consulta
c.execute(text(f"SELECT * FROM zona WHERE zona = '{entrada}'"))
# Segura: la entrada viaja aparte, como parametro
c.execute(text("SELECT * FROM zona WHERE zona = :zona"), {"zona": entrada})""")
P("La regla práctica: nunca construir SQL concatenando texto; usar siempre parámetros. SQLAlchemy lo hace por defecto cuando se usan sus funciones o text() con parámetros.")

doc.add_heading("3.4 Gobernanza de datos", 2)
for o in ["Trazabilidad: la tabla etl_registro guarda de qué fuente vino cada carga, cuántas filas se leyeron, descartaron y cargaron, y por qué.",
          "Auditoría: un trigger registra en auditoria_zona quién modificó o borró una zona, cuándo, y cómo era antes y después (en formato JSON). El registro se guarda con el usuario real de la sesión, y usuario_etl no puede borrarlo. Se probó con una modificación que luego se deshizo: la auditoría apareció dentro de la transacción y desapareció con el ROLLBACK.",
          "Integridad: claves primarias, claves foráneas y restricciones CHECK (distancia entre 0 y 100, tarifa positiva, total hasta 500, fin del viaje posterior al inicio) hacen que la propia base rechace datos imposibles.",
          "Catálogos y diccionario de datos: documentados en la sección 4.1."]: B(o)
P("Limitación: la auditoría cubre solo la tabla zona; cambios en viaje no quedan registrados.", italic=True)

doc.add_heading("3.5 Respaldo y recuperación", 2)
P("Con respaldo.py se hizo una copia con pg_dump en formato comprimido (66 MB, 14 segundos). Para comprobar que sirve de verdad, se restauró con pg_restore en una base distinta (52 segundos) y se compararon los conteos de las 8 tablas, la suma de los totales y el rango de fechas: todo coincidió y el script informó «RESPALDO VALIDO». La base de prueba se eliminó al terminar.")
P("Limitación: el respaldo está en el mismo disco. Para que proteja de un desastre real debe copiarse a otro lugar, como una unidad externa o la nube.", italic=True)

doc.add_heading("3.6 Uso ético y licencias", 2)
for o in ["Los datos de viajes de la TLC son públicos y no traen datos personales. Su página no define una licencia explícita y advierte que no garantiza su exactitud; los términos de nyc.gov dicen que el contenido es de la Ciudad y que su uso requiere permiso de la agencia. Aquí se usan como datos públicos con cita de la fuente; un uso comercial requeriría consultar a la TLC.",
          "El clima viene de Open-Meteo, gratuito para uso no comercial y con atribución (licencia CC BY 4.0). Se cita en las referencias."]: B(o)
salto()

# ---------------- Etapa 4 ----------------
et4 = resto.split("# ---------------- Etapa 4 BD ----------------")[1].split("# ---------------- Pendientes ----------------")[0]
et4 = "\n".join(l for l in et4.split("\n") if not l.lstrip().startswith("PEND("))
et4 = et4.replace('''P("El modelo físico define los tipos de dato, las claves y las restricciones en el motor elegido.")''',
 '''P("El modelo físico define los tipos de dato, las claves y las restricciones en PostgreSQL. Como ejemplo, la tabla principal (el esquema completo está en sql/01_esquema.sql):")
CODE(open("sql/01_esquema.sql", encoding="utf-8").read().split("CREATE TABLE viaje (")[1].split("-- Trazabilidad")[0].join(["CREATE TABLE viaje (", ""]).strip(), 7.5)''')
et4 = et4.replace('"Temperatura (°C), lluvia (mm) y viento (km/h)"],\n]',
 '"Temperatura (°C), lluvia (mm) y viento (km/h)"],\n ["etl_registro", "registro_id, fecha_ejecucion, fuente, filas_leidas, filas_descartadas, filas_cargadas, detalle", "varios", "PK", "Trazabilidad de cada carga"],\n ["auditoria_zona", "auditoria_id, fecha, usuario, operacion, location_id, datos_antes, datos_despues", "varios (JSON)", "PK", "Cambios sobre la tabla zona"],\n]')
et4 = et4.replace('IMG("resultados/g0_diagrama_er.png", 6.2, "Figura 1. Diagrama entidad-relación.")',
 'IMG("resultados/g0_diagrama_er.png", 6.2, "Figura 1. Diagrama entidad-relación. Las tablas etl_registro y auditoria_zona son de control y no tienen claves foráneas.")')
et4 = et4.replace('doc.add_heading("Etapa 4. Modelación", 1)', 'doc.add_heading("Etapa 4. Modelación", 1)\nP("Esta etapa tiene dos partes: la modelación de la base de datos (cómo se organizan los datos) y la modelación analítica (qué se aprende de ellos).")')
et4 = re.sub(r'IMG\("([^"]+)", ([\d.]+),', lambda m: f'IMG("{m.group(1)}", {float(m.group(2))*0.74:.2f},', et4)
exec(et4)
salto()

# ---------------- Etapa 5 ----------------
e5 = open("etapa5_sqlalchemy.py", encoding="utf-8").read()
doc.add_heading("Etapa 5. Implementación en Python con SQLAlchemy y Pandas", 1)
P("El script etapa5_sqlalchemy.py conecta Python con la base usando SQLAlchemy 2 y el controlador psycopg 3. Se conecta como usuario_etl, es decir, con privilegios limitados, y todo lo que escribe se deshace al final para no alterar los datos. Las credenciales se leen del archivo .env.")
doc.add_heading("5.1 Conexión", 2)
CODE("""eng = create_engine(URL.create("postgresql+psycopg", username="usuario_etl",
        password=cfg["PWD_USUARIO_ETL"], host=cfg["PGHOST"],
        port=int(cfg["PGPORT"]), database=cfg["PGDATABASE"]))""")
doc.add_heading("5.2 SQLAlchemy Core", 2)
P("Core trabaja con tablas y expresiones SQL escritas en Python. Se reflejan las tablas existentes con autoload_with y se arma una consulta con join, filtro, agrupación y funciones. Los valores (como la fecha) viajan como parámetros.")
CODE(e5.split("# SELECT + JOIN")[1].split("with eng.connect() as c:")[0].replace(" + JOIN + GROUP BY + func (top 5 barrios por viajes de origen)", "# SELECT + JOIN + GROUP BY + func (top 5 barrios por viajes de origen)"), 7.5)
T(["Barrio", "Viajes (desde el 15 de enero)", "Total promedio (USD)"],
  [["Manhattan", "1.468.153", "22,79"], ["Queens", "135.437", "72,17"], ["Brooklyn", "12.316", "33,01"], ["Unknown", "5.552", "26,78"], ["Bronx", "3.159", "35,68"]], [2.0, 2.6, 1.9])
P("También se probó INSERT, UPDATE y DELETE dentro de una transacción: dentro de ella el cambio es visible («Zona editada»), y después del rollback la zona de prueba ya no existe.")
CODE("""tx = c.begin()
c.execute(insert(zona), {"location_id": 9001, "barrio": "Prueba", ...})
c.execute(update(zona).where(zona.c.location_id == 9001).values(zona="Zona editada"))
c.execute(delete(zona).where(zona.c.location_id == 9001))
tx.rollback()   # nada queda en la base""")
doc.add_heading("5.3 SQLAlchemy ORM", 2)
P("El ORM mapea cada tabla a una clase de Python. Se definieron Zona, TipoPago y Viaje con sus relaciones, de modo que desde un viaje se llega a su zona y a su tipo de pago sin escribir JOIN.")
CODE(e5.split("class Base(DeclarativeBase):")[1].split("SessionLocal = sessionmaker")[0].join(["class Base(DeclarativeBase):", "SessionLocal = sessionmaker(bind=eng)"]).strip(), 7.5)
P("Resultado de consultar los primeros viajes de la zona 132 con la sesión:")
CODE("""Zona 132: JFK Airport | barrio: Queens
  viaje 16 JFK Airport Efectivo 25.45
  viaje 74 JFK Airport Tarjeta de credito 82.69
  viaje 97 JFK Airport Tarjeta de credito 86.25""")
P("La sesión maneja las transacciones: add y flush insertan, y rollback deshace. Al intentar insertar un tipo de pago con clave repetida, SQLAlchemy lanzó IntegrityError y deshizo la operación, como corresponde.")
doc.add_heading("5.4 Pandas: read_sql y to_sql", 2)
P("Pandas lee el resultado de una consulta directamente como tabla (DataFrame) con read_sql, y escribe un DataFrame en la base con to_sql. Aquí se leyó la demanda por hora de la zona 237 con un parámetro, y se escribió una fila de prueba en etl_registro dentro de una transacción que se deshizo.")
CODE(e5.split("df = pd.read_sql")[1].split("print(df)")[0].join(["df = pd.read_sql", ""]).strip() + """
nuevo.to_sql("etl_registro", c, if_exists="append", index=False)""", 7.5)
P("Dato técnico: to_sql intentó primero crear una tabla temporal, y usuario_etl no tiene permiso para crear tablas. Se cambió a escribir sobre una tabla existente, lo que respeta el diseño de seguridad de la Etapa 3.", italic=True)

# ---------------- Resultados ----------------
doc.add_heading("Resultados y visualizaciones", 1)
P("Resumen de lo que encontramos, con el número que lo sostiene:")
T(["Hallazgo", "Evidencia"],
  [["La demanda está muy concentrada", "10 zonas reúnen el 39,7 % de los viajes; Manhattan concentra el 89,7 % de las recogidas (Q1, Q4)"],
   ["Hay un patrón diario claro", "Máximo a las 18 h en días de semana (6.941 viajes/hora); en fin de semana más actividad de madrugada (Q2, Figura 2)"],
   ["Los aeropuertos dejan más ingreso por viaje", "JFK 80,77 USD y LaGuardia 66,35, contra 27,33 de promedio (Q6)"],
   ["La propina solo es confiable con tarjeta", "95,3 % de los viajes con tarjeta tiene propina; en efectivo el taxímetro casi no la registra (Q5)"],
   ["El clima influye poco en este mes", "1 % menos de viajes con lluvia en días de semana, 8 % en fin de semana; confundido con la temperatura (Q3)"],
   ["La demanda de la próxima hora se puede predecir", "El modelo mejora 8 % el error de la línea base (MAE 2,56 frente a 2,78); en las 10 zonas top el error es cercano al 15 %"],
   ["Agregar el clima no mejoró el modelo", "MAE con clima 2,72, peor que sin clima (2,56)"]], [2.5, 4.0])
P("Las figuras de los resultados (Figuras 2 a 5) están en la sección 4.2. El diagrama entidad-relación es la Figura 1.")
salto()

# ---------------- Conclusiones ----------------
doc.add_heading("Conclusiones y recomendaciones", 1)
doc.add_heading("Conclusiones", 2)
for o in ["Se construyó una solución completa y reproducible: tres fuentes integradas en una base PostgreSQL con 8 tablas, consultas SQL, seguridad, modelo predictivo e implementación en Python. Todo se ejecutó y verificó sobre los datos reales.",
          "La demanda de taxis en Nueva York se concentra en pocas zonas y horas. Eso hace que conocer el patrón (zona, hora, día de la semana) y la demanda reciente sea suficiente para predecir la próxima hora con un error cercano al 15 % en las zonas de mayor demanda.",
          "El clima, en este mes y con una sola estación, no mejoró la predicción. Es un resultado honesto: no se puede afirmar que el clima no importe, solo que con estos datos no se ve su efecto.",
          "La calidad de los datos importa: el 3,27 % de los registros tenía valores imposibles y 140.162 viajes venían con vacíos, todos del mismo tipo de registro. Tratarlos de forma explícita y dejar trazabilidad evitó conclusiones erradas.",
          "La seguridad se puede aplicar sin complicar el trabajo: roles con mínimo privilegio, consultas parametrizadas, auditoría y respaldo validado. La prueba de inyección mostró la diferencia entre una consulta vulnerable y una parametrizada."]: B(o)
doc.add_heading("Recomendaciones", 2)
for o in ["Ampliar a 12 meses o más para capturar estacionalidad, feriados y eventos, y volver a medir el efecto del clima.",
          "Usar datos de clima por zona o por varias estaciones, y agregar eventos especiales de la ciudad.",
          "Incluir los demás servicios de la TLC (vehículos de alquiler y aplicaciones) para medir la demanda total y no solo la de taxis amarillos.",
          "Automatizar la carga mensual con el mismo proceso ETL y programar respaldos con copia fuera del equipo.",
          "Consultar a la TLC los permisos de uso de los datos si el proyecto pasara del ámbito académico, y mantener los catálogos al día con cada nueva versión del diccionario de datos oficial.",
          "Extender la auditoría a otras tablas y usar un gestor de secretos en lugar de un archivo .env en un entorno real."]: B(o)

# ---------------- Referencias ----------------
doc.add_heading("Referencias", 1)
for r in ["NYC Taxi & Limousine Commission. «TLC Trip Record Data». nyc.gov/site/tlc/about/tlc-trip-record-data.page (registros de taxis amarillos de enero de 2024 y tabla de zonas de taxi).",
          "NYC Taxi & Limousine Commission. «Data Dictionary - Yellow Taxi Trip Records» (versión del 5 de noviembre de 2026). nyc.gov/assets/tlc/downloads/pdf/data_dictionary_trip_records_yellow.pdf.",
          "City of New York. «Terms of Use». nyc.gov/main/terms-of-use.",
          "NYC Taxi & Limousine Commission. «About TLC». nyc.gov/site/tlc/about/about-tlc.page.",
          "Open-Meteo. «Historical Weather API». open-meteo.com/en/docs/historical-weather-api. Datos bajo licencia CC BY 4.0, gratuitos para uso no comercial.",
          "PostgreSQL Global Development Group. «PostgreSQL 17 Documentation». postgresql.org/docs/17.",
          "SQLAlchemy. «SQLAlchemy 2 Documentation» (Core y ORM). docs.sqlalchemy.org.",
          "pandas. «pandas.read_sql» y «DataFrame.to_sql». pandas.pydata.org/docs.",
          "Pedregosa, F. et al. (2011). «Scikit-learn: Machine Learning in Python». Journal of Machine Learning Research, 12, 2825-2830. Se usó HistGradientBoostingRegressor."]:
    B(r)
doc.add_heading("Anexo: archivos del proyecto", 2)
T(["Archivo", "Qué hace"],
  [["sql/01_esquema.sql", "Crea las tablas, claves y restricciones"], ["cargar_datos.py", "Proceso ETL: extrae, transforma y carga"],
   ["sql/02_consultas.sql, ejecutar_consultas.py", "Las 7 consultas de negocio y su ejecución"], ["sql/03_comandos.sql, ejecutar_comandos.py", "Filtros, vista, índice, DDL, DML y transacciones"],
   ["sql/04_seguridad.sql, seguridad_configurar.py, seguridad_demo.py", "Roles, permisos, vista anonimizada, auditoría y pruebas"],
   ["respaldo.py", "Respaldo con pg_dump y restauración validada"], ["analisis.py", "Calidad, análisis exploratorio, modelo y gráficos"],
   ["etapa5_sqlalchemy.py", "SQLAlchemy (Core y ORM) y Pandas"]], [3.0, 3.5])
doc.save("Trabajo_final_Data_Science.docx"); print("ok")
