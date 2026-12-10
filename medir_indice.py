import re, statistics, psycopg
cfg = dict(l.strip().split("=", 1) for l in open(".env", encoding="ascii") if "=" in l and not l.startswith("#"))
con = psycopg.connect(host=cfg["PGHOST"], port=cfg["PGPORT"], user=cfg["PGUSER"], password=cfg["PGPASSWORD"], dbname=cfg["PGDATABASE"], autocommit=True)
Q = "EXPLAIN ANALYZE SELECT COUNT(*), AVG(total) FROM viaje WHERE pu_location_id = 161 AND hora_clima BETWEEN '2024-01-15' AND '2024-01-21'"
def medir():
    t = []
    for _ in range(9):
        txt = "\n".join(r[0] for r in con.execute(Q).fetchall())
        t.append(float(re.search(r"Execution Time: ([\d.]+) ms", txt).group(1)))
    return t
con.execute("DROP INDEX IF EXISTS idx_viaje_zona_hora"); con.execute("ANALYZE viaje")
sin = medir()
con.execute("CREATE INDEX idx_viaje_zona_hora ON viaje (pu_location_id, hora_clima)"); con.execute("ANALYZE viaje")
con_ = medir()
print("sin indice  (ms):", [round(x) for x in sin], "mediana", round(statistics.median(sin)))
print("con indice  (ms):", [round(x) for x in con_], "mediana", round(statistics.median(con_)))
print("veces mas rapido (medianas):", round(statistics.median(sin) / statistics.median(con_), 1))
