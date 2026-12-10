import psycopg
cfg = dict(l.strip().split("=", 1) for l in open(".env", encoding="ascii") if "=" in l and not l.startswith("#"))
con = psycopg.connect(host=cfg["PGHOST"], port=cfg["PGPORT"], user=cfg["PGUSER"], password=cfg["PGPASSWORD"], dbname=cfg["PGDATABASE"], autocommit=True)
Q = "SELECT COUNT(*), AVG(total) FROM viaje WHERE pu_location_id = 161 AND hora_clima BETWEEN '2024-01-15' AND '2024-01-21'"
def plan(titulo):
    print("\n---", titulo)
    for r in con.execute("EXPLAIN (ANALYZE, BUFFERS) " + Q).fetchall():
        print(r[0])
plan("con indice (estado actual)")
con.execute("SET enable_indexscan = off; SET enable_bitmapscan = off")
plan("forzando a NO usar el indice (recorrido completo)")
con.execute("RESET enable_indexscan; RESET enable_bitmapscan")
print(con.execute("SELECT pg_size_pretty(pg_relation_size('idx_viaje_zona_hora')), pg_size_pretty(pg_relation_size('viaje'))").fetchone())
