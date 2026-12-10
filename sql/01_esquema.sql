-- Esquema de la base taxis_tlc (PostgreSQL 17)
-- Demanda de taxis amarillos, NYC TLC, enero 2024.
-- Se puede ejecutar varias veces: primero elimina las tablas si existen (DROP).

DROP TABLE IF EXISTS viaje CASCADE;
DROP TABLE IF EXISTS clima_hora CASCADE;
DROP TABLE IF EXISTS zona CASCADE;
DROP TABLE IF EXISTS tipo_tarifa CASCADE;
DROP TABLE IF EXISTS tipo_pago CASCADE;
DROP TABLE IF EXISTS proveedor CASCADE;
DROP TABLE IF EXISTS etl_registro CASCADE;

CREATE TABLE proveedor (
    vendor_id    SMALLINT PRIMARY KEY,
    nombre       TEXT NOT NULL
);

CREATE TABLE tipo_pago (
    payment_type_id SMALLINT PRIMARY KEY,
    descripcion     TEXT NOT NULL
);

CREATE TABLE tipo_tarifa (
    ratecode_id  SMALLINT PRIMARY KEY,
    descripcion  TEXT NOT NULL
);

CREATE TABLE zona (
    location_id    SMALLINT PRIMARY KEY,
    barrio         TEXT NOT NULL,
    zona           TEXT,
    tipo_servicio  TEXT
);

CREATE TABLE clima_hora (
    fecha_hora        TIMESTAMP PRIMARY KEY,
    temperatura_c     NUMERIC(5,2),
    precipitacion_mm  NUMERIC(6,2) CHECK (precipitacion_mm >= 0),
    viento_kmh        NUMERIC(6,2) CHECK (viento_kmh >= 0)
);

CREATE TABLE viaje (
    viaje_id            BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    vendor_id           SMALLINT NOT NULL REFERENCES proveedor (vendor_id),
    pickup_datetime     TIMESTAMP NOT NULL,
    dropoff_datetime    TIMESTAMP NOT NULL,
    pasajeros           SMALLINT CHECK (pasajeros >= 0),
    distancia_millas    NUMERIC(8,2) NOT NULL CHECK (distancia_millas > 0 AND distancia_millas <= 100),
    ratecode_id         SMALLINT REFERENCES tipo_tarifa (ratecode_id),
    pu_location_id      SMALLINT NOT NULL REFERENCES zona (location_id),
    do_location_id      SMALLINT NOT NULL REFERENCES zona (location_id),
    payment_type_id     SMALLINT NOT NULL REFERENCES tipo_pago (payment_type_id),
    tarifa              NUMERIC(8,2) NOT NULL CHECK (tarifa > 0),
    extras              NUMERIC(8,2),
    mta_tax             NUMERIC(8,2),
    propina             NUMERIC(8,2) CHECK (propina >= 0),
    peajes              NUMERIC(8,2),
    recargo_mejora      NUMERIC(8,2),
    total               NUMERIC(8,2) NOT NULL CHECK (total <= 500),
    recargo_congestion  NUMERIC(8,2),
    recargo_aeropuerto  NUMERIC(8,2),
    hora_clima          TIMESTAMP NOT NULL REFERENCES clima_hora (fecha_hora),
    CONSTRAINT ck_fin_despues_inicio CHECK (dropoff_datetime > pickup_datetime)
);

-- Trazabilidad de las cargas (gobernanza)
CREATE TABLE etl_registro (
    registro_id        BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    fecha_ejecucion    TIMESTAMPTZ NOT NULL DEFAULT now(),
    fuente             TEXT NOT NULL,
    filas_leidas       INTEGER NOT NULL,
    filas_descartadas  INTEGER NOT NULL DEFAULT 0,
    filas_cargadas     INTEGER NOT NULL,
    detalle            TEXT
);
