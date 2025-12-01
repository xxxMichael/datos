"""
Script de Carga de Datos
Carga los datos transformados al Data Warehouse MySQL
"""

import pandas as pd
import mysql.connector
from mysql.connector import Error
import logging
from config import DB_CONFIG, ETL_CONFIG

# Configurar logging
logging.basicConfig(
    level=ETL_CONFIG['log_level'],
    format='%(asctime)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


class DataLoader:
    """Clase para cargar datos al Data Warehouse"""
    
    def __init__(self):
        self.conn = None
        self.cursor = None
    
    def connect(self):
        """Establece conexión con la base de datos MySQL"""
        try:
            logger.info("Conectando a MySQL...")
            self.conn = mysql.connector.connect(
                host=DB_CONFIG['host'],
                port=DB_CONFIG['port'],
                database=DB_CONFIG['database'],
                user=DB_CONFIG['user'],
                password=DB_CONFIG['password'],
                charset=DB_CONFIG['charset']
            )
            self.cursor = self.conn.cursor()
            logger.info("Conexión exitosa a MySQL")
            
        except Error as e:
            logger.error(f"Error al conectar a MySQL: {str(e)}")
            raise
    
    def disconnect(self):
        """Cierra la conexión con la base de datos"""
        try:
            if self.cursor:
                self.cursor.close()
            if self.conn:
                self.conn.close()
            logger.info("Conexión cerrada")
        except Exception as e:
            logger.error(f"Error al cerrar conexión: {str(e)}")
    
    def truncate_table(self, table_name):
        """Trunca una tabla antes de cargar datos"""
        try:
            logger.info(f"Truncando tabla {table_name}...")
            # MySQL requiere deshabilitar foreign key checks temporalmente
            self.cursor.execute("SET FOREIGN_KEY_CHECKS = 0")
            self.cursor.execute(f"TRUNCATE TABLE {table_name}")
            self.cursor.execute("SET FOREIGN_KEY_CHECKS = 1")
            self.conn.commit()
            logger.info(f"Tabla {table_name} truncada exitosamente")
        except Error as e:
            logger.error(f"Error al truncar tabla {table_name}: {str(e)}")
            raise
    
    def load_dimension_tiempo(self, df):
        """Carga la dimensión tiempo"""
        try:
            logger.info("Cargando dimensión tiempo...")
            
            # Truncar tabla
            self.truncate_table('DimTiempo')
            
            # Preparar query de inserción (MySQL usa %s para placeholders)
            query = """
                INSERT INTO DimTiempo 
                (Fecha, Anio, Trimestre, Mes, NombreMes, Semana, DiaMes, DiaSemana, NombreDiaSemana, EsFinDeSemana)
                VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
            """
            
            # Insertar datos en lotes
            batch_size = ETL_CONFIG['batch_size']
            for i in range(0, len(df), batch_size):
                batch = df.iloc[i:i+batch_size]
                data = [tuple(row) for row in batch.values]
                self.cursor.executemany(query, data)
                self.conn.commit()
                logger.info(f"Insertados {min(i+batch_size, len(df))} de {len(df)} registros")
            
            logger.info(f"Dimensión tiempo cargada: {len(df)} registros")
            
        except Exception as e:
            logger.error(f"Error al cargar dimensión tiempo: {str(e)}")
            self.conn.rollback()
            raise
    
    def load_dimension_producto(self, df):
        """Carga la dimensión producto"""
        try:
            logger.info("Cargando dimensión producto...")
            
            # Truncar tabla
            self.truncate_table('DimProducto')
            
            # Preparar query de inserción
            query = """
                INSERT INTO DimProducto 
                (NombreProducto, Categoria, FechaInicio, FechaFin, EsActual)
                VALUES (%s, %s, %s, %s, %s)
            """
            
            # Insertar datos en lotes
            batch_size = ETL_CONFIG['batch_size']
            for i in range(0, len(df), batch_size):
                batch = df.iloc[i:i+batch_size]
                data = [tuple(row) for row in batch.values]
                self.cursor.executemany(query, data)
                self.conn.commit()
                logger.info(f"Insertados {min(i+batch_size, len(df))} de {len(df)} registros")
            
            logger.info(f"Dimensión producto cargada: {len(df)} registros")
            
        except Exception as e:
            logger.error(f"Error al cargar dimensión producto: {str(e)}")
            self.conn.rollback()
            raise
    
    def load_dimension_cliente(self, df):
        """Carga la dimensión cliente"""
        try:
            logger.info("Cargando dimensión cliente...")
            
            # Truncar tabla
            self.truncate_table('DimCliente')
            
            # Preparar query de inserción
            query = """
                INSERT INTO DimCliente 
                (NombreCliente, Ciudad, Pais, FechaInicio, FechaFin, EsActual)
                VALUES (%s, %s, %s, %s, %s, %s)
            """
            
            # Insertar datos en lotes
            batch_size = ETL_CONFIG['batch_size']
            for i in range(0, len(df), batch_size):
                batch = df.iloc[i:i+batch_size]
                data = [tuple(row) for row in batch.values]
                self.cursor.executemany(query, data)
                self.conn.commit()
                logger.info(f"Insertados {min(i+batch_size, len(df))} de {len(df)} registros")
            
            logger.info(f"Dimensión cliente cargada: {len(df)} registros")
            
        except Exception as e:
            logger.error(f"Error al cargar dimensión cliente: {str(e)}")
            self.conn.rollback()
            raise
    
    def load_fact_ventas(self, df):
        """Carga la tabla de hechos ventas"""
        try:
            logger.info("Cargando tabla de hechos ventas...")
            
            # Truncar tabla
            self.truncate_table('FactVentas')
            
            # Preparar query de inserción
            query = """
                INSERT INTO FactVentas 
                (TiempoID, ProductoID, ClienteID, Cantidad, PrecioUnitario, Descuento, 
                 MontoDescuento, MontoSubtotal, MontoTotal)
                VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s)
            """
            
            # Insertar datos en lotes
            batch_size = ETL_CONFIG['batch_size']
            for i in range(0, len(df), batch_size):
                batch = df.iloc[i:i+batch_size]
                data = [tuple(row) for row in batch.values]
                self.cursor.executemany(query, data)
                self.conn.commit()
                logger.info(f"Insertados {min(i+batch_size, len(df))} de {len(df)} registros")
            
            logger.info(f"Tabla de hechos cargada: {len(df)} registros")
            
        except Exception as e:
            logger.error(f"Error al cargar tabla de hechos: {str(e)}")
            self.conn.rollback()
            raise
    
    def verify_data_quality(self):
        """Verifica la calidad de los datos cargados"""
        try:
            logger.info("Verificando calidad de datos...")
            
            queries = {
                'DimTiempo': 'SELECT COUNT(*) FROM DimTiempo',
                'DimProducto': 'SELECT COUNT(*) FROM DimProducto',
                'DimCliente': 'SELECT COUNT(*) FROM DimCliente',
                'FactVentas': 'SELECT COUNT(*) FROM FactVentas',
                'Ventas_Total': 'SELECT SUM(MontoTotal) FROM FactVentas'
            }
            
            results = {}
            for name, query in queries.items():
                self.cursor.execute(query)
                result = self.cursor.fetchone()[0]
                results[name] = result
                logger.info(f"{name}: {result}")
            
            return results
            
        except Exception as e:
            logger.error(f"Error al verificar calidad de datos: {str(e)}")
            raise


if __name__ == "__main__":
    # Ejemplo de uso
    from extract import DataExtractor
    from transform import DataTransformer
    
    # Extraer datos
    extractor = DataExtractor()
    df_raw = extractor.extract_ventas()
    
    # Transformar datos
    transformer = DataTransformer()
    df_clean = transformer.clean_data(df_raw)
    dim_tiempo = transformer.transform_dimension_tiempo(df_clean)
    dim_producto = transformer.transform_dimension_producto(df_clean)
    dim_cliente = transformer.transform_dimension_cliente(df_clean)
    fact_ventas = transformer.transform_fact_ventas(
        df_clean, dim_tiempo, dim_producto, dim_cliente
    )
    
    # Cargar datos
    loader = DataLoader()
    try:
        loader.connect()
        
        # Cargar dimensiones
        loader.load_dimension_tiempo(dim_tiempo)
        loader.load_dimension_producto(dim_producto)
        loader.load_dimension_cliente(dim_cliente)
        
        # Cargar hechos
        loader.load_fact_ventas(fact_ventas)
        
        # Verificar datos
        results = loader.verify_data_quality()
        
        print("\n=== VERIFICACIÓN DE CARGA ===")
        for key, value in results.items():
            print(f"{key}: {value}")
        
    finally:
        loader.disconnect()
