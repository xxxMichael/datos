"""
Script de Extracción de Datos
Lee los datos crudos desde archivos CSV
"""

import pandas as pd
import logging
from config import RAW_DATA_FILE, ETL_CONFIG

# Configurar logging
logging.basicConfig(
    level=ETL_CONFIG['log_level'],
    format='%(asctime)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


class DataExtractor:
    """Clase para extraer datos desde archivos CSV"""
    
    def __init__(self, file_path=RAW_DATA_FILE):
        self.file_path = file_path
        
    def extract_ventas(self):
        """Extrae los datos de ventas desde el archivo CSV"""
        try:
            logger.info(f"Extrayendo datos desde {self.file_path}")
            
            # Leer el archivo CSV
            df = pd.read_csv(
                self.file_path,
                parse_dates=['fecha'],
                encoding='utf-8'
            )
            
            logger.info(f"Se extrajeron {len(df)} registros")
            logger.info(f"Columnas: {list(df.columns)}")
            
            # Validaciones básicas
            if df.isnull().any().any():
                logger.warning("Se encontraron valores nulos en los datos")
                logger.info(f"Valores nulos por columna:\n{df.isnull().sum()}")
            
            return df
            
        except FileNotFoundError:
            logger.error(f"No se encontró el archivo: {self.file_path}")
            raise
        except Exception as e:
            logger.error(f"Error al extraer datos: {str(e)}")
            raise
    
    def get_data_info(self, df):
        """Obtiene información estadística de los datos"""
        info = {
            'total_registros': len(df),
            'rango_fechas': (df['fecha'].min(), df['fecha'].max()),
            'productos_unicos': df['producto'].nunique(),
            'clientes_unicos': df['cliente'].nunique(),
            'categorias': df['categoria'].unique().tolist(),
            'paises': df['pais'].unique().tolist(),
            'monto_total': (df['cantidad'] * df['precio_unitario'] * (1 - df['descuento'])).sum()
        }
        return info


if __name__ == "__main__":
    # Ejemplo de uso
    extractor = DataExtractor()
    df_ventas = extractor.extract_ventas()
    
    # Mostrar información
    info = extractor.get_data_info(df_ventas)
    logger.info("Información de los datos extraídos:")
    for key, value in info.items():
        logger.info(f"  {key}: {value}")
    
    # Mostrar primeros registros
    print("\nPrimeros 5 registros:")
    print(df_ventas.head())
