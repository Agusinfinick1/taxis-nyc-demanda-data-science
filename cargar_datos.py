"""ETL: crea el esquema y carga las tres fuentes en PostgreSQL (base taxis_tlc)."""
import io, json, os, sys, urllib.request
import pandas as pd
from sqlalchemy import create_engine, text
from sqlalchemy.engine import URL

# ---- Conexion: las credenciales salen del archivo .env (no estan escritas en el codigo) ----
cfg = {}
for linea in open(".env", encoding="ascii"):
    if "=" in linea and not linea.startswith("#"):
        k, v = linea.strip().split("=", 1); cfg[k] = v
engine = create_engine(URL.create("postgresql+psycopg", username=cfg["PGUSER"], password=cfg["PGPASSWORD"],
                                  host=cfg["PGHOST"], port=int(cfg["PGPORT"]), database=cfg["PGDATABASE"]))

# ---- 1. Esquema (Etapa 2) ----
with engine.begin() as con:
    con.exec_driver_sql(open("sql/01_esquema.sql", encoding="utf-8").read())
print("esquema creado")

def registrar(con, fuente, leidas, descartadas, cargadas, detalle=""):
    con.execute(text("INSERT INTO etl_registro (fuente, filas_leidas, filas_descartadas, filas_cargadas, detalle) "
                     "VALUES (:f, :l, :d, :c, :t)"), dict(f=fuente, l=leidas, d=descartadas, c=cargadas, t=detalle))

# ---- 2. Catalogos ----
# Descripciones confirmadas en fuentes; los codigos presentes en los datos sin descripcion confirmada quedan marcados.
SC = "Sin confirmar (codigo presente en los datos)"
proveedor = pd.DataFrame({"vendor_id": [1, 2, 6], "nombre": ["Creative Mobile Technologies", "VeriFone", SC]})
tipo_pago = pd.DataFrame({"payment_type_id": [0, 1, 2, 3, 4],
                          "descripcion": [SC, "Tarjeta de credito", "Efectivo", "Sin cargo", "Disputa"]})
tipo_tarifa = pd.DataFrame({"ratecode_id": [1, 2, 3, 4, 5, 6, 99],
                            "descripcion": ["Tarifa estandar", "JFK", "Newark", "Nassau o Westchester",
                                            "Tarifa negociada", "Viaje grupal", SC]})
with engine.begin() as con:
    for nom, df in (("proveedor", proveedor), ("tipo_pago", tipo_pago), ("tipo_tarifa", tipo_tarifa)):
        df.to_sql(nom, con, if_exists="append", index=False)
        registrar(con, f"catalogo {nom}", len(df), 0, len(df), "carga manual de catalogo")

# ---- 3. Zonas (CSV) ----
# keep_default_na=False: el texto "N/A" de la fuente (zonas 264 y 265) se conserva tal cual y no se vuelve nulo
z = pd.read_csv("datos_crudos/taxi_zone_lookup.csv", keep_default_na=False)
z = z.rename(columns={"LocationID": "location_id", "Borough": "barrio", "Zone": "zona", "service_zone": "tipo_servicio"})
with engine.begin() as con:
    z.to_sql("zona", con, if_exists="append", index=False)
    registrar(con, "taxi_zone_lookup.csv", len(z), 0, len(z), "zonas 264 y 265 traen el texto N/A en la fuente: se conserva tal cual")

# ---- 4. Clima (API Open-Meteo, copia guardada en CSV) ----
cl = pd.read_csv("datos_crudos/clima_enero2024.csv", parse_dates=["fecha_hora"])
with engine.begin() as con:
    cl.to_sql("clima_hora", con, if_exists="append", index=False)
    registrar(con, "Open-Meteo archive API (enero 2024)", len(cl), 0, len(cl), "una consulta, un punto: centro de Nueva York")

# ---- 5. Viajes (Parquet): limpieza + carga ----
v = pd.read_parquet("datos_crudos/yellow_tripdata_2024-01.parquet")
n0 = len(v)
ini, fin = pd.Timestamp("2024-01-01"), pd.Timestamp("2024-02-01")
dur = v.tpep_dropoff_datetime - v.tpep_pickup_datetime
valido = (v.tpep_pickup_datetime.between(ini, fin, inclusive="left") & (dur > pd.Timedelta(0)) & (dur <= pd.Timedelta(hours=5))
          & (v.trip_distance > 0) & (v.trip_distance <= 100) & (v.fare_amount > 0) & (v.total_amount <= 500)
          & (v.tip_amount >= 0))
v = v[valido].copy()
v["hora_clima"] = v.tpep_pickup_datetime.dt.floor("h")
v = v.rename(columns={"VendorID": "vendor_id", "tpep_pickup_datetime": "pickup_datetime",
                      "tpep_dropoff_datetime": "dropoff_datetime", "passenger_count": "pasajeros",
                      "trip_distance": "distancia_millas", "RatecodeID": "ratecode_id", "PULocationID": "pu_location_id",
                      "DOLocationID": "do_location_id", "payment_type": "payment_type_id", "fare_amount": "tarifa",
                      "extra": "extras", "tip_amount": "propina", "tolls_amount": "peajes",
                      "improvement_surcharge": "recargo_mejora", "total_amount": "total",
                      "congestion_surcharge": "recargo_congestion", "Airport_fee": "recargo_aeropuerto"})
cols = ["vendor_id", "pickup_datetime", "dropoff_datetime", "pasajeros", "distancia_millas", "ratecode_id",
        "pu_location_id", "do_location_id", "payment_type_id", "tarifa", "extras", "mta_tax", "propina", "peajes",
        "recargo_mejora", "total", "recargo_congestion", "recargo_aeropuerto", "hora_clima"]
v = v[cols]
for c in ("pasajeros", "ratecode_id"):
    v[c] = v[c].astype("Int64")

# COPY es el metodo mas rapido de PostgreSQL para cargar millones de filas; to_sql seria mucho mas lento.
raw = engine.raw_connection()
try:
    cur = raw.cursor()
    with cur.copy(f"COPY viaje ({', '.join(cols)}) FROM STDIN WITH (FORMAT csv)") as cp:
        for i in range(0, len(v), 200_000):
            cp.write(v.iloc[i:i + 200_000].to_csv(index=False, header=False))
    raw.commit()
finally:
    raw.close()
with engine.begin() as con:
    registrar(con, "yellow_tripdata_2024-01.parquet", n0, n0 - len(v), len(v),
              "descartados por fecha fuera de mes, duracion<=0 o >5h, distancia<=0 o >100, tarifa<=0, total>500, propina<0")
print("viajes cargados:", len(v), "de", n0)
