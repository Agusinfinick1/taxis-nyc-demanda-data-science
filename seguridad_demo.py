"""Pruebas de seguridad: permisos por rol, auditoria e inyeccion SQL. Todo lo que modifica datos se deshace."""
import psycopg
from sqlalchemy import create_engine, text
from sqlalchemy.engine import URL

cfg = dict(l.strip().split("=", 1) for l in open(".env", encoding="ascii") if "=" in l and not l.startswith("#"))
def conectar(usuario):
    return psycopg.connect(host=cfg["PGHOST"], port=cfg["PGPORT"], user=usuario,
                           password=cfg["PWD_" + usuario.upper()], dbname=cfg["PGDATABASE"], autocommit=False)

def intentar(titulo, usuario, sentencia, esperar_error):
    con = conectar(usuario)
    try:
        cur = con.execute(sentencia)
        res = cur.fetchmany(3) if cur.description else "ok"
        con.rollback()
        veredicto = "FALLO: se permitio" if esperar_error else "OK"
        print(f"[{veredicto}] {usuario}: {titulo} -> {res}")
    except psycopg.errors.InsufficientPrivilege as e:
        veredicto = "OK (denegado)" if esperar_error else "FALLO: se denego"
        print(f"[{veredicto}] {usuario}: {titulo} -> {str(e).splitlines()[0]}")
    finally:
        con.close()

print("--- Permisos por rol")
intentar("leer viajes", "usuario_analista", "SELECT COUNT(*) FROM viaje", False)
intentar("insertar en zona", "usuario_analista", "INSERT INTO zona VALUES (901,'X','X','X')", True)
intentar("borrar tabla", "usuario_analista", "DROP TABLE zona", True)
intentar("crear tabla", "usuario_analista", "CREATE TABLE t_prueba (a int)", True)
intentar("insertar en etl_registro", "usuario_etl", "INSERT INTO etl_registro (fuente, filas_leidas, filas_cargadas) VALUES ('prueba', 1, 1)", False)
intentar("borrar tabla", "usuario_etl", "DROP TABLE zona", True)
intentar("borrar la auditoria", "usuario_etl", "DELETE FROM auditoria_zona", True)
intentar("leer tabla viaje", "usuario_externo", "SELECT COUNT(*) FROM viaje", True)
intentar("leer tabla zona", "usuario_externo", "SELECT COUNT(*) FROM zona", True)
intentar("leer vista anonimizada", "usuario_externo", "SELECT * FROM v_viaje_anonimizada LIMIT 3", False)

print("\n--- Auditoria: el ETL modifica una zona (la transaccion se deshace despues)")
con = conectar("usuario_etl")
con.execute("UPDATE zona SET zona = 'Zona modificada en la prueba' WHERE location_id = 5")
fila = con.execute("SELECT usuario, operacion, location_id, datos_antes->>'zona', datos_despues->>'zona' FROM auditoria_zona ORDER BY auditoria_id DESC LIMIT 1").fetchone()
print("registro de auditoria dentro de la transaccion:", fila)
con.rollback()
tras = con.execute("SELECT zona FROM zona WHERE location_id = 5").fetchone()
n = con.execute("SELECT COUNT(*) FROM auditoria_zona").fetchone()
con.close()
print("despues del ROLLBACK: zona 5 =", tras[0], "| filas de auditoria =", n[0])

print("\n--- Inyeccion SQL: busqueda de una zona por nombre, ejecutada con el usuario de solo lectura")
entradas = {"normal": "Arden Heights",
            "ataque 1 (devolver todo)": "x' OR '1'='1",
            "ataque 2 (leer nombres de tablas)": "x' UNION SELECT 0, tablename, schemaname FROM pg_tables WHERE schemaname='public' --"}
con = conectar("usuario_analista")
print("Version VULNERABLE (se arma el texto SQL pegando la entrada):")
for k, e in entradas.items():
    filas = con.execute(f"SELECT location_id, zona, barrio FROM zona WHERE zona = '{e}'").fetchall()
    ejemplo = filas[0][1:] if filas else None
    print(f"  {k}: {len(filas)} filas, primera: {ejemplo}")
con.close()
eng = create_engine(URL.create("postgresql+psycopg", username="usuario_analista", password=cfg["PWD_USUARIO_ANALISTA"],
                               host=cfg["PGHOST"], port=int(cfg["PGPORT"]), database=cfg["PGDATABASE"]))
print("Version PARAMETRIZADA (SQLAlchemy text() con :zona):")
with eng.connect() as c:
    for k, e in entradas.items():
        filas = c.execute(text("SELECT location_id, zona, barrio FROM zona WHERE zona = :zona"), {"zona": e}).fetchall()
        print(f"  {k}: {len(filas)} filas")
