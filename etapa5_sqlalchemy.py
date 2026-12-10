"""Etapa 5: Python + SQLAlchemy (Core y ORM) + Pandas (read_sql / to_sql).
Se conecta como usuario_etl (minimo privilegio). Todo lo que escribe se deshace o se limpia al final."""
import datetime as dt
import pandas as pd
from sqlalchemy import (create_engine, text, select, func, insert, update, delete,
                        MetaData, Table, ForeignKey, SmallInteger, Text, Numeric, BigInteger, DateTime)
from sqlalchemy.engine import URL
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column, relationship, Session, sessionmaker

cfg = dict(l.strip().split("=", 1) for l in open(".env", encoding="ascii") if "=" in l and not l.startswith("#"))
eng = create_engine(URL.create("postgresql+psycopg", username="usuario_etl", password=cfg["PWD_USUARIO_ETL"],
                               host=cfg["PGHOST"], port=int(cfg["PGPORT"]), database=cfg["PGDATABASE"]))

# ---------------------------------------------------------------- CORE
print("=== CORE ===")
md = MetaData()
zona = Table("zona", md, autoload_with=eng)          # reflexion: lee la estructura desde la BD
viaje = Table("viaje", md, autoload_with=eng)
print("Columnas de zona:", [c.name for c in zona.columns])

# SELECT + JOIN + GROUP BY + func (top 5 barrios por viajes de origen)
q = (select(zona.c.barrio, func.count().label("viajes"), func.round(func.avg(viaje.c.total), 2).label("total_prom"))
     .join(zona, viaje.c.pu_location_id == zona.c.location_id)
     .where(viaje.c.pickup_datetime >= dt.datetime(2024, 1, 15))      # valor enlazado como parametro
     .group_by(zona.c.barrio).order_by(func.count().desc()).limit(5))
with eng.connect() as c:
    for f in c.execute(q):
        print("  ", f.barrio, f.viajes, f.total_prom)

    # text() parametrizado
    r = c.execute(text("SELECT count(*) FROM viaje WHERE pu_location_id = :z"), {"z": 132}).scalar()
    print("Viajes desde zona 132 (JFK):", r)

# INSERT / UPDATE / DELETE en una transaccion que se DESHACE (rollback)
with eng.connect() as c:
    tx = c.begin()
    c.execute(insert(zona), {"location_id": 9001, "barrio": "Prueba", "zona": "Zona de prueba", "tipo_servicio": "Test"})
    c.execute(update(zona).where(zona.c.location_id == 9001).values(zona="Zona editada"))
    print("Dentro de la transaccion:", c.execute(select(zona.c.zona).where(zona.c.location_id == 9001)).scalar())
    c.execute(delete(zona).where(zona.c.location_id == 9001))
    tx.rollback()
    print("Tras rollback existe zona 9001:",
          c.execute(select(func.count()).select_from(zona).where(zona.c.location_id == 9001)).scalar() == 1)

# ---------------------------------------------------------------- ORM
print("\n=== ORM ===")
class Base(DeclarativeBase):
    pass

class Zona(Base):
    __tablename__ = "zona"
    location_id: Mapped[int] = mapped_column(SmallInteger, primary_key=True)
    barrio: Mapped[str] = mapped_column(Text)
    zona: Mapped[str | None] = mapped_column(Text)
    tipo_servicio: Mapped[str | None] = mapped_column(Text)
    viajes_origen: Mapped[list["Viaje"]] = relationship(back_populates="origen", foreign_keys="Viaje.pu_location_id")

class TipoPago(Base):
    __tablename__ = "tipo_pago"
    payment_type_id: Mapped[int] = mapped_column(SmallInteger, primary_key=True)
    descripcion: Mapped[str] = mapped_column(Text)

class Viaje(Base):
    __tablename__ = "viaje"
    viaje_id: Mapped[int] = mapped_column(BigInteger, primary_key=True)
    pickup_datetime: Mapped[DateTime] = mapped_column(DateTime)
    distancia_millas: Mapped[float] = mapped_column(Numeric(8, 2))
    pu_location_id: Mapped[int] = mapped_column(ForeignKey("zona.location_id"))
    payment_type_id: Mapped[int] = mapped_column(ForeignKey("tipo_pago.payment_type_id"))
    total: Mapped[float] = mapped_column(Numeric(8, 2))
    origen: Mapped["Zona"] = relationship(back_populates="viajes_origen", foreign_keys=[pu_location_id])
    pago: Mapped["TipoPago"] = relationship()

SessionLocal = sessionmaker(bind=eng)

with SessionLocal() as s:                       # Session: se cierra sola al salir
    z = s.get(Zona, 132)
    print("Zona 132:", z.zona, "| barrio:", z.barrio)
    v = s.scalars(select(Viaje).where(Viaje.pu_location_id == 132).order_by(Viaje.viaje_id).limit(3)).all()
    for x in v:                                 # relationship: acceso a tablas relacionadas
        print("  viaje", x.viaje_id, x.origen.zona, x.pago.descripcion, float(x.total))

    # add + commit + rollback ante error
    nueva = Zona(location_id=9002, barrio="Prueba", zona="ORM prueba", tipo_servicio="Test")
    s.add(nueva)
    s.flush()
    print("Insertada (aun sin commit):", s.get(Zona, 9002).zona)
    s.rollback()                                # equivalente a un error: se deshace
    print("Tras rollback existe 9002:", s.get(Zona, 9002) is not None)

# Manejo de error: violar una clave foranea provoca rollback automatico
try:
    with SessionLocal() as s:
        s.execute(insert(TipoPago.__table__).values(payment_type_id=1, descripcion="duplicado"))
        s.commit()
except Exception as e:
    print("Error esperado (clave duplicada):", type(e).__name__)

# ---------------------------------------------------------------- PANDAS
print("\n=== PANDAS ===")
df = pd.read_sql(text("""SELECT date_trunc('hour', pickup_datetime) AS hora, count(*) AS viajes
                         FROM viaje WHERE pu_location_id = :z GROUP BY 1 ORDER BY 1 LIMIT 5"""), eng, params={"z": 237})
print(df)

# to_sql: usuario_etl no puede crear tablas (minimo privilegio), asi que se agrega (append)
# a etl_registro dentro de una transaccion que se deshace.
nuevo = pd.DataFrame([{"fuente": "prueba_etapa5", "filas_leidas": 10, "filas_descartadas": 1,
                       "filas_cargadas": 9, "detalle": "demo to_sql"}])
with eng.connect() as c:
    tx = c.begin()
    nuevo.to_sql("etl_registro", c, if_exists="append", index=False)
    n = c.execute(text("SELECT count(*) FROM etl_registro WHERE fuente='prueba_etapa5'")).scalar()
    print("Filas escritas con to_sql (dentro de la transaccion):", n)
    tx.rollback()
    print("Tras rollback:", c.execute(text("SELECT count(*) FROM etl_registro WHERE fuente='prueba_etapa5'")).scalar())
eng.dispose()
