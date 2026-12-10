"""Ejecuta sql/03_comandos.sql sentencia por sentencia, mide el tiempo y muestra los resultados."""
import re, time
import psycopg

cfg = dict(l.strip().split("=", 1) for l in open(".env", encoding="ascii") if "=" in l and not l.startswith("#"))
con = psycopg.connect(host=cfg["PGHOST"], port=cfg["PGPORT"], user=cfg["PGUSER"], password=cfg["PGPASSWORD"],
                      dbname=cfg["PGDATABASE"], autocommit=True)
src = open("sql/03_comandos.sql", encoding="utf-8").read()
partes = re.split(r"(?m)^-- @C(\d+): ", src)[1:]
for i in range(0, len(partes), 2):
    num, cuerpo = partes[i], partes[i + 1]
    titulo, sql = cuerpo.split("\n", 1)
    print(f"\n=== C{num}: {titulo}")
    for st in [s.strip() for s in sql.split(";") if s.strip() and not s.strip().startswith("--")]:
        t0 = time.perf_counter()
        cur = con.execute(st)
        ms = (time.perf_counter() - t0) * 1000
        etiqueta = " ".join(st.split())[:105]
        if cur.description:
            cols = [d.name for d in cur.description]
            print(f"> {etiqueta}  [{ms:.0f} ms]")
            print("   ", cols)
            filas = cur.fetchall()
            if st.upper().startswith("EXPLAIN"):  # solo las lineas utiles del plan
                filas = [r for r in filas if "Scan" in r[0] or "Execution Time" in r[0]]
            for r in filas[:12]:
                print("   ", r)
        else:
            print(f"> {etiqueta}  [{ms:.0f} ms]  OK")
