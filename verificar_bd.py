import pandas as pd
from sqlalchemy import create_engine
from sqlalchemy.engine import URL
cfg = dict(l.strip().split("=", 1) for l in open(".env", encoding="ascii") if "=" in l and not l.startswith("#"))
e = create_engine(URL.create("postgresql+psycopg", username=cfg["PGUSER"], password=cfg["PGPASSWORD"],
                             host=cfg["PGHOST"], port=int(cfg["PGPORT"]), database=cfg["PGDATABASE"]))
pd.set_option("display.width", 220); pd.set_option("display.max_colwidth", 90)
q = lambda s: pd.read_sql(s, e)
print(q("""SELECT 'proveedor' t, count(*) n FROM proveedor UNION ALL SELECT 'tipo_pago', count(*) FROM tipo_pago
UNION ALL SELECT 'tipo_tarifa', count(*) FROM tipo_tarifa UNION ALL SELECT 'zona', count(*) FROM zona
UNION ALL SELECT 'clima_hora', count(*) FROM clima_hora UNION ALL SELECT 'viaje', count(*) FROM viaje
UNION ALL SELECT 'etl_registro', count(*) FROM etl_registro"""))
print(q("SELECT fuente, filas_leidas, filas_descartadas, filas_cargadas FROM etl_registro ORDER BY registro_id"))
print(q("SELECT min(pickup_datetime) desde, max(pickup_datetime) hasta, count(DISTINCT pu_location_id) zonas FROM viaje"))
print(q("SELECT count(*) sin_pasajeros FROM viaje WHERE pasajeros IS NULL"))
print(q("""SELECT z.barrio, count(*) viajes FROM viaje v JOIN zona z ON z.location_id = v.pu_location_id
GROUP BY z.barrio ORDER BY viajes DESC"""))
print(q("""SELECT conname, contype FROM pg_constraint WHERE conrelid = 'viaje'::regclass ORDER BY contype, conname"""))
