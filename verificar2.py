import pandas as pd
v = pd.read_parquet("datos_crudos/yellow_tripdata_2024-01.parquet")
z = pd.read_csv("datos_crudos/taxi_zone_lookup.csv")
usados = set(v.PULocationID) | set(v.DOLocationID)
print("zonas usadas en viajes sin fila en la tabla de zonas:", sorted(usados - set(z.LocationID)))
print("zonas de la tabla nunca usadas:", len(set(z.LocationID) - usados))
print("filas de la tabla de zonas con Zone vacia o 'Unknown':", z[z.Zone.isna() | z.Zone.astype(str).str.contains("Unknown|NV|N/A", na=False)].to_dict("records"))
print("IDs duplicados en zonas:", int(z.LocationID.duplicated().sum()))
