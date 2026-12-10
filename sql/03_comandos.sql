-- Otros comandos SQL del enunciado (Etapa 2): filtros, vista, indice, DDL/DML y transacciones.
-- Cada bloque empieza con "-- @C": titulo. Las sentencias se separan con punto y coma.

-- @C1: Filtros: DISTINCT, LIKE, IN, BETWEEN, AND, OR, NOT, ORDER BY
SELECT DISTINCT barrio FROM zona ORDER BY barrio;
SELECT location_id, zona, barrio FROM zona WHERE zona LIKE '%Airport%' OR zona LIKE '%Penn Station%' ORDER BY zona;
SELECT zona, barrio, tipo_servicio FROM zona WHERE barrio IN ('Queens', 'Brooklyn', 'Bronx') AND NOT tipo_servicio = 'Boro Zone' ORDER BY barrio, zona;
SELECT payment_type_id, COUNT(*) AS viajes, MIN(distancia_millas) AS min_millas, MAX(distancia_millas) AS max_millas FROM viaje WHERE distancia_millas BETWEEN 10 AND 20 AND (total > 60 OR propina > 15) GROUP BY payment_type_id ORDER BY viajes DESC;

-- @C2: Tratamiento de nulos: COALESCE y NULLIF
SELECT COALESCE(pasajeros::text, 'sin dato') AS pasajeros, COUNT(*) AS viajes, ROUND(AVG(total), 2) AS total_promedio FROM viaje GROUP BY pasajeros ORDER BY pasajeros NULLS LAST;
SELECT ROUND(AVG(distancia_millas / NULLIF(EXTRACT(EPOCH FROM (dropoff_datetime - pickup_datetime)) / 3600.0, 0)), 1) AS velocidad_promedio_mph FROM viaje;

-- @C3: Vista: demanda por zona y hora
CREATE OR REPLACE VIEW v_demanda_zona_hora AS SELECT v.pu_location_id AS zona_id, z.zona, z.barrio, v.hora_clima AS hora, COUNT(*) AS viajes, ROUND(AVG(v.total), 2) AS total_promedio, c.temperatura_c, c.precipitacion_mm FROM viaje v JOIN zona z ON z.location_id = v.pu_location_id JOIN clima_hora c ON c.fecha_hora = v.hora_clima GROUP BY v.pu_location_id, z.zona, z.barrio, v.hora_clima, c.temperatura_c, c.precipitacion_mm;
SELECT zona, hora, viajes, total_promedio, temperatura_c, precipitacion_mm FROM v_demanda_zona_hora WHERE zona = 'JFK Airport' ORDER BY viajes DESC LIMIT 5;

-- @C4: Indice: tiempo de una consulta sin indice y con indice
DROP INDEX IF EXISTS idx_viaje_zona_hora;
ANALYZE viaje;
EXPLAIN ANALYZE SELECT COUNT(*), AVG(total) FROM viaje WHERE pu_location_id = 161 AND hora_clima BETWEEN '2024-01-15' AND '2024-01-21';
CREATE INDEX idx_viaje_zona_hora ON viaje (pu_location_id, hora_clima);
ANALYZE viaje;
EXPLAIN ANALYZE SELECT COUNT(*), AVG(total) FROM viaje WHERE pu_location_id = 161 AND hora_clima BETWEEN '2024-01-15' AND '2024-01-21';

-- @C5: DDL y DML sobre una tabla de prueba (CREATE, ALTER, INSERT, UPDATE, DELETE, DROP)
DROP TABLE IF EXISTS zona_prueba;
CREATE TABLE zona_prueba AS SELECT * FROM zona WHERE barrio = 'Staten Island';
ALTER TABLE zona_prueba ADD COLUMN revisada BOOLEAN DEFAULT false;
INSERT INTO zona_prueba (location_id, barrio, zona, tipo_servicio) VALUES (900, 'Prueba', 'Zona de ejemplo', 'Boro Zone');
UPDATE zona_prueba SET revisada = true WHERE zona LIKE 'Arden%' OR location_id = 900;
SELECT location_id, barrio, zona, revisada FROM zona_prueba WHERE revisada ORDER BY location_id;
DELETE FROM zona_prueba WHERE location_id = 900;
SELECT COUNT(*) AS filas_en_zona_prueba FROM zona_prueba;

-- @C6: Transacciones: ROLLBACK deshace y COMMIT confirma
BEGIN;
DELETE FROM zona_prueba;
SELECT COUNT(*) AS filas_dentro_de_la_transaccion FROM zona_prueba;
ROLLBACK;
SELECT COUNT(*) AS filas_despues_del_rollback FROM zona_prueba;
BEGIN;
UPDATE zona_prueba SET revisada = true;
COMMIT;
SELECT COUNT(*) FILTER (WHERE revisada) AS revisadas_despues_del_commit FROM zona_prueba;
DROP TABLE zona_prueba;
