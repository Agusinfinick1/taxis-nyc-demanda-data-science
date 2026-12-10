"""Crea roles y usuarios con contrasenas aleatorias (guardadas en .env) y aplica sql/04_seguridad.sql."""
import secrets, string
import psycopg
from psycopg import sql

def leer_env():
    return dict(l.strip().split("=", 1) for l in open(".env", encoding="ascii") if "=" in l and not l.startswith("#"))

cfg = leer_env()
con = psycopg.connect(host=cfg["PGHOST"], port=cfg["PGPORT"], user=cfg["PGUSER"], password=cfg["PGPASSWORD"],
                      dbname=cfg["PGDATABASE"], autocommit=True)

usuarios = {"usuario_analista": "rol_lectura", "usuario_etl": "rol_etl", "usuario_externo": "rol_externo"}
# Primero, la parte idempotente: eliminar usuarios y roles anteriores
for nombre in list(usuarios) + list(usuarios.values()):
    if con.execute("SELECT 1 FROM pg_roles WHERE rolname = %s", (nombre,)).fetchone():
        con.execute(sql.SQL("DROP OWNED BY {}").format(sql.Identifier(nombre)))
        con.execute(sql.SQL("DROP ROLE {}").format(sql.Identifier(nombre)))

nuevas = {}
for u, r in usuarios.items():
    con.execute(sql.SQL("CREATE ROLE {} NOLOGIN").format(sql.Identifier(r)))
    pw = "".join(secrets.choice(string.ascii_letters + string.digits) for _ in range(24))
    con.execute(sql.SQL("CREATE ROLE {} LOGIN PASSWORD {} IN ROLE {}").format(sql.Identifier(u), sql.Literal(pw), sql.Identifier(r)))
    nuevas[u] = pw

con.execute(open("sql/04_seguridad.sql", encoding="utf-8").read())

# Guardar las contrasenas solo en .env (que esta en .gitignore); se reemplazan las anteriores
lineas = [l for l in open(".env", encoding="ascii").read().splitlines() if not l.startswith("PWD_")]
lineas += [f"PWD_{u.upper()}={pw}" for u, pw in nuevas.items()]
open(".env", "w", encoding="ascii").write("\n".join(lineas) + "\n")
print("roles creados:", ", ".join(usuarios.values()))
print("usuarios creados:", ", ".join(usuarios))
print("contrasenas guardadas en .env (no se muestran)")
