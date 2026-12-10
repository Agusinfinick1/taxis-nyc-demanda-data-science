import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch

VERDE = "#04804A"; CLARO = "#E3F5EC"; INK = "#0B0F0D"; GRIS = "#5E6A64"

tablas = {
    "proveedor": (0.2, 8.2, ["PK vendor_id", "nombre"]),
    "tipo_pago": (0.2, 5.6, ["PK payment_type_id", "descripcion"]),
    "tipo_tarifa": (0.2, 3.0, ["PK ratecode_id", "descripcion"]),
    "zona": (0.2, 0.2, ["PK location_id", "barrio", "zona", "tipo_servicio"]),
    "clima_hora": (9.6, 8.0, ["PK fecha_hora", "temperatura_c", "precipitacion_mm", "viento_kmh"]),
    "auditoria_zona": (9.6, 3.9, ["PK auditoria_id", "fecha", "usuario", "operacion", "location_id", "datos_antes", "datos_despues"]),
    "etl_registro": (9.6, 0.2, ["PK registro_id", "fecha_ejecucion", "fuente", "filas_leidas", "filas_descartadas", "filas_cargadas", "detalle"]),
    "viaje": (4.6, 0.2, [
        "PK viaje_id", "FK vendor_id", "FK payment_type_id", "FK ratecode_id",
        "FK pu_location_id (recogida)", "FK do_location_id (destino)", "FK hora_clima",
        "pickup_datetime", "dropoff_datetime", "pasajeros", "distancia_millas",
        "tarifa", "propina", "peajes", "total"]),
}
W = {"viaje": 4.3, "clima_hora": 3.3, "auditoria_zona": 3.3, "etl_registro": 3.3}
fig, ax = plt.subplots(figsize=(11, 8.6))
ax.set_xlim(0, 13); ax.set_ylim(0, 11.2); ax.axis("off")
pos = {}
for nom, (x, y, cols) in tablas.items():
    w = W.get(nom, 3.2); h = 0.95 + 0.36 * len(cols)
    ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.02,rounding_size=0.12",
                                fc=CLARO, ec=VERDE, lw=1.6))
    ax.add_patch(FancyBboxPatch((x, y + h - 0.5), w, 0.5, boxstyle="round,pad=0.02,rounding_size=0.12",
                                fc=VERDE, ec=VERDE))
    ax.text(x + w / 2, y + h - 0.25, nom, ha="center", va="center", color="white", fontweight="bold", fontsize=11)
    for i, c in enumerate(cols):
        ax.text(x + 0.15, y + h - 0.78 - 0.36 * i, c, va="center", fontsize=8.8,
                color=INK, fontweight="bold" if c.startswith("PK") else "normal")
    pos[nom] = (x, y, w, h)

def linea(a, b, txt, ya=None, yb=None):
    xa, ya0, wa, ha = pos[a]; xb, yb0, wb, hb = pos[b]
    p1 = (xa + wa, ya if ya else ya0 + ha / 2)
    p2 = (xb, yb if yb else yb0 + hb / 2)
    ax.annotate("", xy=p1, xytext=p2, arrowprops=dict(arrowstyle="-|>", color=GRIS, lw=1.3))
    ax.text((p1[0] + p2[0]) / 2 + (-0.6 if "recogida" in txt else 0), (p1[1] + p2[1]) / 2 + 0.2, txt, fontsize=8.5,
            color=GRIS, ha="center", bbox=dict(fc="white", ec="none", pad=1))

vy = pos["viaje"][1]; vh = pos["viaje"][3]
linea("proveedor", "viaje", "1 : N", ya=pos["proveedor"][1] + 0.5, yb=vy + vh - 0.8)
linea("tipo_pago", "viaje", "1 : N", ya=pos["tipo_pago"][1] + 0.5, yb=vy + vh - 1.5)
linea("tipo_tarifa", "viaje", "1 : N", ya=pos["tipo_tarifa"][1] + 0.5, yb=vy + vh - 2.2)
linea("zona", "viaje", "1 : N (recogida y destino)", ya=pos["zona"][1] + 0.9, yb=vy + 2.4)
# viaje -> clima
x, y, w, h = pos["viaje"]; cx, cy, cw, ch = pos["clima_hora"]
ax.annotate("", xy=(cx, cy + 0.6), xytext=(x + w, y + h - 2.8), arrowprops=dict(arrowstyle="-|>", color=GRIS, lw=1.3))
ax.text(9.1, 6.2, "1 : N", fontsize=8.5, color=GRIS, bbox=dict(fc="white", ec="none", pad=1))
ax.text(0.2, 10.9,"Diagrama entidad-relacion: demanda de taxis amarillos, NYC TLC (enero 2024)", fontsize=12.5,
        fontweight="bold", color=INK)
ax.text(9.6, 7.6, "auditoria_zona: la llena un trigger de zona", fontsize=7.5, color=GRIS)
ax.text(9.6, 3.55, "etl_registro: trazabilidad de cargas (sin FK)", fontsize=7.5, color=GRIS, va="top") if False else None
ax.text(0.2, 10.5, "PK = clave primaria, FK = clave foranea. La flecha apunta a la tabla referenciada (la del lado 1).",
        fontsize=9, color=GRIS)
fig.tight_layout(); fig.savefig("resultados/g0_diagrama_er.png", dpi=140); print("ok")
