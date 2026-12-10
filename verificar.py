import pandas as pd, numpy as np
v = pd.read_parquet("datos_crudos/yellow_tripdata_2024-01.parquet")
cols = ["passenger_count", "RatecodeID", "store_and_fwd_flag", "congestion_surcharge", "Airport_fee"]
m = v[cols].isna()
print("mismas filas en las 5 columnas con vacios:", bool((m.all(axis=1) | (~m.any(axis=1))).all()))
print("filas con vacios en todas / en alguna:", int(m.all(axis=1).sum()), int(m.any(axis=1).sum()))
print("pago 0 == filas con vacios:", bool(((v.payment_type == 0) == m.all(axis=1)).all()))
cash = v[v.payment_type == 2].tip_amount
print("propina efectivo: max", cash.max(), "| cuantas > 0:", int((cash > 0).sum()), "de", len(cash))
# Clima: recalculo independiente con la tabla guardada
cl = pd.read_csv("datos_crudos/clima_enero2024.csv", parse_dates=["fecha_hora"])
print("horas clima:", len(cl), "| nulos:", int(cl.isna().sum().sum()), "| horas con lluvia:", int((cl.precipitacion_mm > 0).sum()))
print("rango fechas clima:", cl.fecha_hora.min(), cl.fecha_hora.max(), "| temp min/max:", cl.temperatura_c.min(), cl.temperatura_c.max())
# Recalculo de viajes por hora limpios y rezago
ini, fin = pd.Timestamp("2024-01-01"), pd.Timestamp("2024-02-01")
dur = v.tpep_dropoff_datetime - v.tpep_pickup_datetime
ok = (v.tpep_pickup_datetime.between(ini, fin, inclusive="left") & (dur > pd.Timedelta(0)) & (dur <= pd.Timedelta(hours=5))
      & (v.trip_distance > 0) & (v.trip_distance <= 100) & (v.fare_amount > 0) & (v.total_amount <= 500))
print("limpios recalculados:", int(ok.sum()), "(esperado 2867721)")
c = v[ok]
print("participacion Manhattan recogidas:",
      round((c.merge(pd.read_csv("datos_crudos/taxi_zone_lookup.csv"), left_on="PULocationID", right_on="LocationID").Borough == "Manhattan").mean() * 100, 1), "%")
# Cobertura de la hora de clima para cada viaje limpio
h = c.tpep_pickup_datetime.dt.floor("h")
print("viajes limpios sin hora de clima:", int((~h.isin(cl.fecha_hora)).sum()))
# Codigos distintos presentes (para catalogos)
print("vendor:", sorted(v.VendorID.unique()), "| ratecode:", sorted(v.RatecodeID.dropna().unique()), "| pago:", sorted(v.payment_type.unique()))
print("zonas en viajes que no estan en la tabla de zonas:", sorted(set(v.PULocationID) | set(v.DOLocationID) - set(pd.read_csv("datos_crudos/taxi_zone_lookup.csv").LocationID)))
