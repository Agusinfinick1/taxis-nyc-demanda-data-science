-- Seguridad y gobernanza (Etapa 3). Los roles y usuarios (con sus contrasenas) los crea seguridad_configurar.py;
-- este archivo define permisos, la vista anonimizada y la auditoria.

-- 1. Nadie obtiene permisos por defecto
REVOKE ALL ON DATABASE taxis_tlc FROM PUBLIC;
REVOKE ALL ON ALL TABLES IN SCHEMA public FROM PUBLIC;

-- 2. Vista anonimizada: sin identificador, hora redondeada, barrio en vez de zona, distancia redondeada
CREATE OR REPLACE VIEW v_viaje_anonimizada AS
SELECT date_trunc('hour', v.pickup_datetime)  AS hora_inicio,
       zp.barrio                              AS barrio_recogida,
       zd.barrio                              AS barrio_destino,
       v.pasajeros,
       ROUND(v.distancia_millas, 0)           AS distancia_millas_redondeada,
       tp.descripcion                         AS tipo_pago,
       v.tarifa, v.propina, v.total
FROM viaje v
JOIN zona zp       ON zp.location_id = v.pu_location_id
JOIN zona zd       ON zd.location_id = v.do_location_id
JOIN tipo_pago tp  ON tp.payment_type_id = v.payment_type_id;

-- 3. Auditoria de cambios en la tabla de zonas (trazabilidad)
CREATE TABLE IF NOT EXISTS auditoria_zona (
    auditoria_id   BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    fecha          TIMESTAMPTZ NOT NULL DEFAULT now(),
    usuario        TEXT NOT NULL DEFAULT session_user,
    operacion      TEXT NOT NULL,
    location_id    SMALLINT,
    datos_antes    JSONB,
    datos_despues  JSONB
);

CREATE OR REPLACE FUNCTION fn_auditar_zona() RETURNS trigger
LANGUAGE plpgsql SECURITY DEFINER SET search_path = public AS $$
BEGIN
    INSERT INTO auditoria_zona (operacion, location_id, datos_antes, datos_despues)
    VALUES (TG_OP, COALESCE(NEW.location_id, OLD.location_id), to_jsonb(OLD),
            CASE WHEN TG_OP = 'DELETE' THEN NULL ELSE to_jsonb(NEW) END);
    RETURN COALESCE(NEW, OLD);
END;
$$;

DROP TRIGGER IF EXISTS tr_auditar_zona ON zona;
CREATE TRIGGER tr_auditar_zona AFTER UPDATE OR DELETE ON zona
    FOR EACH ROW EXECUTE FUNCTION fn_auditar_zona();

-- 4. Permisos por rol (minimo privilegio)
GRANT CONNECT ON DATABASE taxis_tlc TO rol_lectura, rol_etl, rol_externo;
GRANT USAGE ON SCHEMA public TO rol_lectura, rol_etl, rol_externo;

GRANT SELECT ON ALL TABLES IN SCHEMA public TO rol_lectura;

GRANT SELECT, INSERT, UPDATE, DELETE ON ALL TABLES IN SCHEMA public TO rol_etl;
REVOKE INSERT, UPDATE, DELETE ON auditoria_zona FROM rol_etl;   -- el ETL no puede borrar la auditoria

GRANT SELECT ON v_viaje_anonimizada, v_demanda_zona_hora TO rol_externo;
