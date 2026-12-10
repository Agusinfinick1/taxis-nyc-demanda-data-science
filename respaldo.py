"""Respaldo con pg_dump, restauracion en una base distinta y comparacion de conteos."""
import os, subprocess, time, datetime
import psycopg
from psycopg import sql

BIN = r"C:\Program Files\PostgreSQL\17\bin"
cfg = dict(l.strip().split("=", 1) for l in open(".env", encoding="ascii") if "=" in l and not l.startswith("#"))
env = dict(os.environ, PGPASSWORD=cfg["PGPASSWORD"])
os.makedirs("respaldos", exist_ok=True)
archivo = f"respaldos/taxis_tlc_{datetime.datetime.now():%Y%m%d_%H%M}.dump"
conex = dict(host=cfg["PGHOST"], port=cfg["PGPORT"], user=cfg["PGUSER"], password=cfg["PGPASSWORD"])

def run(cmd):
    r = subprocess.run(cmd, env=env, capture_output=True, text=True)
    if r.returncode != 0:
        raise SystemExit(r.stderr)
    return r

t0 = time.perf_counter()
run([f"{BIN}\\pg_dump.exe", "-h", cfg["PGHOST"], "-p", cfg["PGPORT"], "-U", cfg["PGUSER"], "-Fc", "-f", archivo, cfg["PGDATABASE"]])
print(f"respaldo creado: {archivo} ({os.path.getsize(archivo) / 1e6:.0f} MB, {time.perf_counter() - t0:.0f} s)")

# Restaurar en una base nueva, distinta de la original
adm = psycopg.connect(dbname="postgres", autocommit=True, **conex)
adm.execute("DROP DATABASE IF EXISTS taxis_tlc_restauracion")
adm.execute("CREATE DATABASE taxis_tlc_restauracion")
t0 = time.perf_counter()
run([f"{BIN}\\pg_restore.exe", "-h", cfg["PGHOST"], "-p", cfg["PGPORT"], "-U", cfg["PGUSER"], "-d", "taxis_tlc_restauracion", archivo])
print(f"restauracion en base nueva lista ({time.perf_counter() - t0:.0f} s)")

tablas = ["viaje", "zona", "clima_hora", "tipo_pago", "tipo_tarifa", "proveedor", "etl_registro", "auditoria_zona"]
orig = psycopg.connect(dbname=cfg["PGDATABASE"], **conex)
rest = psycopg.connect(dbname="taxis_tlc_restauracion", **conex)
todo_igual = True
for t in tablas:
    q = sql.SQL("SELECT COUNT(*) FROM {}").format(sql.Identifier(t))
    a, b = orig.execute(q).fetchone()[0], rest.execute(q).fetchone()[0]
    todo_igual &= (a == b)
    print(f"  {t}: original {a} | restaurada {b} | {'igual' if a == b else 'DISTINTO'}")
chk = "SELECT ROUND(SUM(total), 2), MIN(pickup_datetime), MAX(pickup_datetime) FROM viaje"
print("  suma de totales y rango de fechas:", orig.execute(chk).fetchone() == rest.execute(chk).fetchone() and "iguales" or "DISTINTOS")
orig.close(); rest.close()
adm.execute("DROP DATABASE taxis_tlc_restauracion")   # la base de prueba se elimina al terminar
print("verificacion:", "RESPALDO VALIDO" if todo_igual else "REVISAR")
