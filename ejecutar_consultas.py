"""Ejecuta las consultas de sql/02_consultas.sql y guarda los resultados en resultados/consultas/."""
import os, re, time
import pandas as pd
from sqlalchemy import create_engine, text
from sqlalchemy.engine import URL

cfg = dict(l.strip().split("=", 1) for l in open(".env", encoding="ascii") if "=" in l and not l.startswith("#"))
engine = create_engine(URL.create("postgresql+psycopg", username=cfg["PGUSER"], password=cfg["PGPASSWORD"],
                                  host=cfg["PGHOST"], port=int(cfg["PGPORT"]), database=cfg["PGDATABASE"]))
os.makedirs("resultados/consultas", exist_ok=True)
pd.set_option("display.width", 250); pd.set_option("display.max_columns", 30); pd.set_option("display.max_rows", 80)

src = open("sql/02_consultas.sql", encoding="utf-8").read()
bloques = re.split(r"(?m)^-- @Q(\d+): ", src)[1:]
for i in range(0, len(bloques), 2):
    num, cuerpo = bloques[i], bloques[i + 1]
    cabecera, sql = cuerpo.split("\n", 1)
    nombre, utilidad = [s.strip() for s in cabecera.split("|", 1)]
    t0 = time.perf_counter()
    df = pd.read_sql(text(sql), engine)
    seg = time.perf_counter() - t0
    df.to_csv(f"resultados/consultas/Q{num}.csv", index=False, encoding="utf-8-sig")
    print(f"\n=== Q{num}: {nombre}  ({seg:.1f} s, {len(df)} filas)\nUtilidad: {utilidad}")
    print(df.head(24).to_string(index=False))
