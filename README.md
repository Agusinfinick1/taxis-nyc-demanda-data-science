# Predicción de la demanda de taxis amarillos de Nueva York

Trabajo final de Fundamentos de Data Science (UTEM, sección 302). Solución de Data Science con datos de la
Comisión de Taxis y Limusinas de Nueva York (TLC), enero de 2024: SQL, seguridad e integración,
modelación y Python con SQLAlchemy y Pandas.

## Requisitos
- Python 3.11 con: pandas, pyarrow, SQLAlchemy 2, psycopg 3, scikit-learn, matplotlib, python-docx, python-pptx
- PostgreSQL 17
- Archivo `.env` (copiar de `.env.example`; no se sube al repositorio)

## Datos (no incluidos, son públicos)
Colocar en `datos_crudos/`:
- `yellow_tripdata_2024-01.parquet` y `taxi_zone_lookup.csv`: página «TLC Trip Record Data» de la TLC
- `clima_enero2024.csv`: API de Open-Meteo (archivo histórico, lat 40.7128, lon -74.0060), licencia CC BY 4.0

## Orden de ejecución
| Paso | Archivo | Qué hace |
|---|---|---|
| 1 | `sql/01_esquema.sql`, `cargar_datos.py` | Crea las tablas y carga los datos (ETL) |
| 2 | `sql/02_consultas.sql`, `ejecutar_consultas.py` | 7 consultas de negocio |
| 2 | `sql/03_comandos.sql`, `ejecutar_comandos.py` | Filtros, vista, índice, DDL, DML, transacciones |
| 3 | `seguridad_configurar.py`, `sql/04_seguridad.sql`, `seguridad_demo.py` | Roles, vista anonimizada, auditoría, inyección SQL |
| 3 | `respaldo.py` | Respaldo con pg_dump y restauración validada |
| 4 | `analisis.py`, `diagrama_er.py` | Calidad, análisis exploratorio, modelo y gráficos |
| 5 | `etapa5_sqlalchemy.py` | SQLAlchemy (Core y ORM) y Pandas |
| - | `armar_informe.py`, `armar_presentacion.py` | Generan el informe (Word) y la presentación |

Los resultados (gráficos y tablas) quedan en `resultados/`.
