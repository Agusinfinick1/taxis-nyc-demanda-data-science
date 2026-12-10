-- Consultas de negocio (Etapa 2). Cada bloque empieza con "-- @Q": nombre | utilidad.

-- @Q1: Zonas con mas demanda y su peso en el total | Dice donde se concentran los viajes; sirve para decidir en que zonas reforzar el servicio.
SELECT z.zona,
       z.barrio,
       COUNT(*)                                          AS viajes,
       ROUND(100.0 * COUNT(*) / SUM(COUNT(*)) OVER (), 2) AS porcentaje_del_total,
       ROUND(AVG(v.total), 2)                            AS total_promedio_usd
FROM viaje v
INNER JOIN zona z ON z.location_id = v.pu_location_id
GROUP BY z.zona, z.barrio
ORDER BY viajes DESC
LIMIT 10;

-- @Q2: Demanda promedio por hora del dia, en dias de semana y fines de semana | Muestra el patron diario y cuando conviene tener mas taxis disponibles.
WITH viajes_hora AS (
    SELECT hora_clima AS hora, COUNT(*) AS viajes
    FROM viaje
    GROUP BY hora_clima
)
SELECT EXTRACT(HOUR FROM hora)::int AS hora_del_dia,
       CASE WHEN EXTRACT(ISODOW FROM hora) IN (6, 7) THEN 'Fin de semana'
            ELSE 'Dia de semana' END AS tipo_dia,
       ROUND(AVG(viajes))            AS viajes_promedio_por_hora
FROM viajes_hora
GROUP BY 1, 2
ORDER BY tipo_dia, hora_del_dia;

-- @Q3: Efecto de la lluvia en la demanda | Responde la pregunta de negocio sobre el clima: cuanto cambia la demanda cuando llueve.
WITH viajes_hora AS (
    SELECT hora_clima, COUNT(*) AS viajes
    FROM viaje
    GROUP BY hora_clima
)
SELECT CASE WHEN EXTRACT(ISODOW FROM c.fecha_hora) IN (6, 7) THEN 'Fin de semana'
            ELSE 'Dia de semana' END                  AS tipo_dia,
       CASE WHEN c.precipitacion_mm > 0 THEN 'Con lluvia'
            ELSE 'Sin lluvia' END                     AS condicion,
       COUNT(*)                                       AS horas,
       ROUND(AVG(COALESCE(vh.viajes, 0)))             AS viajes_promedio_por_hora,
       ROUND(AVG(c.temperatura_c), 1)                 AS temperatura_promedio_c
FROM clima_hora c
LEFT JOIN viajes_hora vh ON vh.hora_clima = c.fecha_hora
GROUP BY 1, 2
ORDER BY 1, 2;

-- @Q4: Las tres zonas mas demandadas de cada barrio | Permite comparar barrios y ver si la demanda esta concentrada en pocas zonas dentro de cada uno.
WITH por_zona AS (
    SELECT z.barrio, z.zona, COUNT(*) AS viajes
    FROM viaje v
    INNER JOIN zona z ON z.location_id = v.pu_location_id
    GROUP BY z.barrio, z.zona
),
ranking AS (
    SELECT barrio, zona, viajes,
           RANK()       OVER (PARTITION BY barrio ORDER BY viajes DESC) AS posicion,
           SUM(viajes)  OVER (PARTITION BY barrio)                      AS viajes_del_barrio
    FROM por_zona
)
SELECT barrio, posicion, zona, viajes,
       ROUND(100.0 * viajes / viajes_del_barrio, 1) AS porcentaje_del_barrio
FROM ranking
WHERE posicion <= 3
ORDER BY barrio, posicion;

-- @Q5: Tarifa y propina segun el tipo de pago | Muestra cuanto aporta la propina por tipo de pago y que datos son confiables (la propina en efectivo casi no se registra).
SELECT tp.descripcion                                               AS tipo_pago,
       COUNT(*)                                                     AS viajes,
       ROUND(AVG(v.tarifa), 2)                                      AS tarifa_promedio_usd,
       ROUND(AVG(v.propina), 2)                                     AS propina_promedio_usd,
       ROUND(100.0 * AVG(CASE WHEN v.propina > 0 THEN 1 ELSE 0 END), 1) AS porcentaje_con_propina,
       ROUND(100.0 * SUM(v.propina) / NULLIF(SUM(v.tarifa), 0), 1)  AS propina_sobre_tarifa_pct
FROM viaje v
INNER JOIN tipo_pago tp ON tp.payment_type_id = v.payment_type_id
GROUP BY tp.descripcion
HAVING COUNT(*) > 1000
ORDER BY viajes DESC;

-- @Q6: Zonas de mayor ingreso por viaje que el promedio general | Identifica zonas donde cada viaje deja mas ingreso (por ejemplo, aeropuertos), mas alla del volumen.
SELECT z.zona,
       z.barrio,
       COUNT(*)               AS viajes,
       ROUND(AVG(v.total), 2) AS total_promedio_usd
FROM viaje v
INNER JOIN zona z ON z.location_id = v.pu_location_id
GROUP BY z.zona, z.barrio
HAVING COUNT(*) >= 500
   AND AVG(v.total) > (SELECT AVG(total) FROM viaje)
ORDER BY total_promedio_usd DESC
LIMIT 10;

-- @Q7: Zonas sin ningun viaje de recogida | Detecta zonas sin demanda registrada; sirve para revisar cobertura y calidad de los datos.
SELECT z.location_id, z.barrio, z.zona, COUNT(v.viaje_id) AS viajes
FROM viaje v
RIGHT JOIN zona z ON z.location_id = v.pu_location_id
GROUP BY z.location_id, z.barrio, z.zona
HAVING COUNT(v.viaje_id) = 0
ORDER BY z.location_id;
