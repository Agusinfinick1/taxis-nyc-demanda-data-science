"""Calidad, clima, exploracion y modelo de demanda (sin SQL). Enero 2024, taxi amarillo NYC (TLC)."""
import json, os, urllib.request
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from sklearn.ensemble import HistGradientBoostingRegressor
from sklearn.metrics import mean_absolute_error

os.makedirs("resultados", exist_ok=True)
plt.rcParams.update({"figure.dpi": 130, "axes.spines.top": False, "axes.spines.right": False, "font.size": 10})
VERDE = "#04804A"; GRIS = "#8A948E"

# ---------- 1. Carga ----------
v = pd.read_parquet("datos_crudos/yellow_tripdata_2024-01.parquet")
z = pd.read_csv("datos_crudos/taxi_zone_lookup.csv")
n0 = len(v)

# ---------- 2. Calidad de datos: reglas y cuantos casos afectan ----------
ini, fin = pd.Timestamp("2024-01-01"), pd.Timestamp("2024-02-01")
reglas = {
    "Hora de inicio fuera de enero 2024": ~v.tpep_pickup_datetime.between(ini, fin, inclusive="left"),
    "Fin anterior o igual al inicio": v.tpep_dropoff_datetime <= v.tpep_pickup_datetime,
    "Duracion mayor a 5 horas": (v.tpep_dropoff_datetime - v.tpep_pickup_datetime) > pd.Timedelta(hours=5),
    "Distancia cero o mayor a 100 millas": (v.trip_distance <= 0) | (v.trip_distance > 100),
    "Tarifa menor o igual a cero": v.fare_amount <= 0,
    "Total mayor a 500 dolares": v.total_amount > 500,
    "Propina negativa": v.tip_amount < 0,
    "Sin dato de pasajeros": v.passenger_count.isna(),
}
tab = pd.DataFrame({"regla": list(reglas), "casos": [int(m.sum()) for m in reglas.values()]})
tab["porcentaje"] = (tab.casos / n0 * 100).round(2)
malo = np.zeros(n0, bool)
for m in reglas.values():
    malo |= m.to_numpy()
tab.loc[len(tab)] = ["Viajes con al menos una falla", int(malo.sum()), round(malo.mean() * 100, 2)]
tab.to_csv("resultados/calidad_reglas.csv", index=False, encoding="utf-8-sig")
print(tab.to_string(index=False))

# Pago 0 y vacios coinciden?
print("pago=0 y pasajeros vacios coinciden:", int(((v.payment_type == 0) & v.passenger_count.isna()).sum()), "de", int((v.payment_type == 0).sum()))

# Viajes limpios: se descartan los que fallan reglas de fecha, duracion, distancia y tarifa (no los vacios de pasajeros)
descartar = (reglas["Hora de inicio fuera de enero 2024"] | reglas["Fin anterior o igual al inicio"]
             | reglas["Duracion mayor a 5 horas"] | reglas["Distancia cero o mayor a 100 millas"]
             | reglas["Tarifa menor o igual a cero"] | reglas["Total mayor a 500 dolares"])
c = v[~descartar.to_numpy()].copy()
print("viajes originales:", n0, "| limpios:", len(c), "| descartados:", int(descartar.sum()))

# ---------- 3. Clima (API Open-Meteo) ----------
ruta_clima = "datos_crudos/clima_enero2024.csv"
if not os.path.exists(ruta_clima):
    url = ("https://archive-api.open-meteo.com/v1/archive?latitude=40.7128&longitude=-74.0060"
           "&start_date=2024-01-01&end_date=2024-01-31&hourly=temperature_2m,precipitation,wind_speed_10m"
           "&timezone=America%2FNew_York")
    with urllib.request.urlopen(url, timeout=60) as r:
        h = json.load(r)["hourly"]
    pd.DataFrame({"fecha_hora": h["time"], "temperatura_c": h["temperature_2m"],
                  "precipitacion_mm": h["precipitation"], "viento_kmh": h["wind_speed_10m"]}).to_csv(ruta_clima, index=False)
cl = pd.read_csv(ruta_clima, parse_dates=["fecha_hora"])

# ---------- 4. Demanda por zona y hora (grilla completa, con ceros) ----------
c["hora"] = c.tpep_pickup_datetime.dt.floor("h")
d = c.groupby(["PULocationID", "hora"]).size().rename("viajes").reset_index()
zonas = sorted(d.PULocationID.unique())
horas = pd.date_range("2024-01-01", "2024-01-31 23:00", freq="h")
grid = pd.MultiIndex.from_product([zonas, horas], names=["PULocationID", "hora"]).to_frame(index=False)
d = grid.merge(d, how="left", on=["PULocationID", "hora"]).fillna({"viajes": 0})
d = d.merge(cl, how="left", left_on="hora", right_on="fecha_hora").drop(columns="fecha_hora")
d["h"] = d.hora.dt.hour; d["dow"] = d.hora.dt.dayofweek; d["dia"] = d.hora.dt.day
d["llueve"] = (d.precipitacion_mm > 0).astype(int)
d = d.merge(z[["LocationID", "Borough"]], left_on="PULocationID", right_on="LocationID", how="left")
print("filas de demanda:", len(d), "| con clima:", int(d.temperatura_c.notna().sum()))

# ---------- 5. Exploracion ----------
tot_h = d.groupby("hora").viajes.sum().reset_index()
tot_h["finde"] = tot_h.hora.dt.dayofweek >= 5
tot_h["h"] = tot_h.hora.dt.hour
perfil = tot_h.groupby(["finde", "h"]).viajes.mean().unstack(0)
fig, ax = plt.subplots(figsize=(7, 3.6))
ax.plot(perfil.index, perfil[False], color=VERDE, lw=2.2, label="Dia de semana")
ax.plot(perfil.index, perfil[True], color=GRIS, lw=2.2, label="Fin de semana")
ax.set_xlabel("Hora del dia"); ax.set_ylabel("Viajes por hora (toda la ciudad)"); ax.legend(frameon=False)
ax.set_title("La demanda sigue un patron diario claro", loc="left", fontweight="bold")
fig.tight_layout(); fig.savefig("resultados/g1_demanda_por_hora.png"); plt.close(fig)

top = c.groupby("PULocationID").size().sort_values(ascending=False).head(10)
nom = z.set_index("LocationID").Zone
fig, ax = plt.subplots(figsize=(7, 3.8))
ax.barh([nom[i] for i in top.index][::-1], top.values[::-1], color=VERDE)
ax.set_xlabel("Viajes en enero 2024")
ax.set_title("Diez zonas concentran el 40 % de los viajes", loc="left", fontweight="bold")
fig.tight_layout(); fig.savefig("resultados/g2_top_zonas.png"); plt.close(fig)
print("top zonas:\n", pd.DataFrame({"zona": [nom[i] for i in top.index], "viajes": top.values}).to_string(index=False))
print("participacion top10:", round(top.sum() / len(c) * 100, 1), "%")

bor = c.merge(z[["LocationID", "Borough"]], left_on="PULocationID", right_on="LocationID").Borough.value_counts()
print("viajes por barrio:\n", bor.to_string())

# Clima: viajes por hora segun lluvia (toda la ciudad)
tot_h = tot_h.merge(cl, left_on="hora", right_on="fecha_hora")
tot_h["llueve"] = tot_h.precipitacion_mm > 0
cmp = tot_h.groupby(["finde", "llueve"]).viajes.mean().unstack()
print("viajes/hora segun lluvia (filas: finde False/True):\n", cmp.round(0).to_string())
print("horas con lluvia:", int(tot_h.llueve.sum()), "de", len(tot_h))
print("correlacion viajes-temperatura:", round(tot_h.viajes.corr(tot_h.temperatura_c), 3),
      "| viajes-precipitacion:", round(tot_h.viajes.corr(tot_h.precipitacion_mm), 3))

# Propina y tarifa
cc = c[c.payment_type.isin([1, 2])]
print("propina promedio pago tarjeta (1):", round(cc[cc.payment_type == 1].tip_amount.mean(), 2),
      "| efectivo (2):", round(cc[cc.payment_type == 2].tip_amount.mean(), 2))
print("tarifa promedio:", round(c.fare_amount.mean(), 2), "| total promedio:", round(c.total_amount.mean(), 2))
print("% viajes con propina > 0:", round((c.tip_amount > 0).mean() * 100, 1))

# ---------- 6. Modelo ----------
d = d.sort_values(["PULocationID", "hora"]).reset_index(drop=True)
d["lag1"] = d.groupby("PULocationID").viajes.shift(1)
d["lag168"] = d.groupby("PULocationID").viajes.shift(168)
d = d[d.dia >= 8].copy()  # desde el dia 8 existe la misma hora de la semana anterior
train = d[d.dia <= 24]; test = d[d.dia >= 25]
y_tr, y_te = train.viajes, test.viajes

# Linea base: promedio historico por zona, hora y dia de semana
base = train.groupby(["PULocationID", "dow", "h"]).viajes.mean().rename("pred_base").reset_index()
tb = test.merge(base, how="left", on=["PULocationID", "dow", "h"]).fillna({"pred_base": 0})
mae_base = mean_absolute_error(tb.viajes, tb.pred_base)

# Modelo sin clima y con clima
orden = train.groupby("PULocationID").viajes.sum().sort_values(ascending=False).index
cod = {z_: (i if i < 250 else 250) for i, z_ in enumerate(orden)}
train = train.assign(zona_cod=train.PULocationID.map(cod)).reset_index(drop=True)
test = test.assign(zona_cod=test.PULocationID.map(cod).fillna(250).astype(int)).reset_index(drop=True)
y_tr, y_te = train.viajes, test.viajes
X1 = ["zona_cod", "h", "dow", "lag1", "lag168"]
X2 = X1 + ["temperatura_c", "precipitacion_mm", "viento_kmh"]
res = {}
for nombre, cols in [("sin_clima", X1), ("con_clima", X2)]:
    m = HistGradientBoostingRegressor(loss="poisson", max_iter=400, learning_rate=0.05, min_samples_leaf=40,
                                      categorical_features=[0], random_state=42)
    m.fit(train[cols], y_tr)
    p = np.clip(m.predict(test[cols]), 0, None)
    res[nombre] = (mean_absolute_error(y_te, p), p)
print("MAE base (promedio zona-hora-dia):", round(mae_base, 3))
print("MAE modelo sin clima:", round(res["sin_clima"][0], 3))
print("MAE modelo con clima:", round(res["con_clima"][0], 3))
print("promedio real de viajes por zona-hora en prueba:", round(y_te.mean(), 3), "| mediana:", y_te.median())
# MAE relativo en zonas de alta demanda
alta = test.PULocationID.isin(top.index[:10])
print("MAE con clima en las 10 zonas top:", round(mean_absolute_error(y_te[alta], res["con_clima"][1][alta.to_numpy()]), 2),
      "| promedio real en esas zonas:", round(y_te[alta].mean(), 1))

fig, ax = plt.subplots(figsize=(7, 3.4))
nombres = ["Linea base", "Modelo sin clima", "Modelo con clima"]
vals = [mae_base, res["sin_clima"][0], res["con_clima"][0]]
ax.bar(nombres, vals, color=[VERDE if x == min(vals) else GRIS for x in vals])
for i, x in enumerate(vals):
    ax.text(i, x, f"{x:.2f}", ha="center", va="bottom")
ax.set_ylabel("Error medio absoluto (viajes por zona-hora)")
ax.set_title("Comparacion de modelos en la ultima semana", loc="left", fontweight="bold")
fig.tight_layout(); fig.savefig("resultados/g3_modelos.png"); plt.close(fig)

t1 = test.assign(pred=res["con_clima"][1])
z1 = t1[t1.PULocationID == top.index[0]]
fig, ax = plt.subplots(figsize=(7, 3.4))
ax.plot(z1.hora, z1.viajes, color=GRIS, lw=1.6, label="Real")
ax.plot(z1.hora, z1.pred, color=VERDE, lw=1.6, label="Prediccion")
import matplotlib.dates as mdates
ax.xaxis.set_major_locator(mdates.DayLocator()); ax.xaxis.set_major_formatter(mdates.DateFormatter("%d-%b"))
ax.set_ylabel("Viajes por hora"); ax.legend(frameon=False)
ax.set_title(f"Zona {nom[top.index[0]]}: real vs predicho", loc="left", fontweight="bold")
fig.tight_layout(); fig.savefig("resultados/g4_real_vs_predicho.png"); plt.close(fig)
print("listo")
