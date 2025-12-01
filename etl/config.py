"""
Configuración del Proceso ETL
Data Warehouse: DW_Ventas
"""

import os
from pathlib import Path

# Rutas del proyecto
BASE_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = BASE_DIR / 'data'
SQL_DIR = BASE_DIR / 'sql'

# Archivos de datos
RAW_DATA_FILE = DATA_DIR / 'ventas_raw.csv'

# Configuración de la base de datos MySQL
DB_CONFIG = {
    'host': 'localhost',
    'port': 3306,
    'database': 'DW_Ventas',
    'user': 'root',
    'password': 'root',
    'charset': 'utf8mb4',
    'use_pure': True
}

# Nota: Cambiar 'user' y 'password' según tu instalación de MySQL

# Configuración del proceso ETL
ETL_CONFIG = {
    'batch_size': 1000,
    'log_level': 'INFO',
    'date_format': '%Y-%m-%d'
}

# Mapeo de nombres de meses
MESES_ESPANOL = {
    1: 'Enero',
    2: 'Febrero',
    3: 'Marzo',
    4: 'Abril',
    5: 'Mayo',
    6: 'Junio',
    7: 'Julio',
    8: 'Agosto',
    9: 'Septiembre',
    10: 'Octubre',
    11: 'Noviembre',
    12: 'Diciembre'
}

# Mapeo de días de la semana
DIAS_SEMANA_ESPANOL = {
    0: 'Lunes',
    1: 'Martes',
    2: 'Miércoles',
    3: 'Jueves',
    4: 'Viernes',
    5: 'Sábado',
    6: 'Domingo'
}
