"""
Script de Transformación de Datos
Limpia y transforma los datos para el Data Warehouse
"""

import pandas as pd
import numpy as np
import logging
from datetime import datetime
from config import ETL_CONFIG, MESES_ESPANOL, DIAS_SEMANA_ESPANOL

# Configurar logging
logging.basicConfig(
    level=ETL_CONFIG['log_level'],
    format='%(asctime)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


class DataTransformer:
    """Clase para transformar datos según el modelo dimensional"""
    
    def __init__(self):
        pass
    
    def transform_dimension_tiempo(self, df):
        """Transforma los datos para la dimensión tiempo"""
        try:
            logger.info("Transformando dimensión tiempo...")
            
            # Obtener fechas únicas
            fechas_unicas = pd.DataFrame(df['fecha'].unique(), columns=['Fecha'])
            fechas_unicas['Fecha'] = pd.to_datetime(fechas_unicas['Fecha'])
            fechas_unicas = fechas_unicas.sort_values('Fecha')
            
            # Crear atributos de tiempo
            dim_tiempo = pd.DataFrame()
            dim_tiempo['Fecha'] = fechas_unicas['Fecha']
            dim_tiempo['Anio'] = fechas_unicas['Fecha'].dt.year
            dim_tiempo['Trimestre'] = fechas_unicas['Fecha'].dt.quarter
            dim_tiempo['Mes'] = fechas_unicas['Fecha'].dt.month
            dim_tiempo['NombreMes'] = dim_tiempo['Mes'].map(MESES_ESPANOL)
            dim_tiempo['Semana'] = fechas_unicas['Fecha'].dt.isocalendar().week
            dim_tiempo['DiaMes'] = fechas_unicas['Fecha'].dt.day
            dim_tiempo['DiaSemana'] = fechas_unicas['Fecha'].dt.dayofweek
            dim_tiempo['NombreDiaSemana'] = dim_tiempo['DiaSemana'].map(DIAS_SEMANA_ESPANOL)
            dim_tiempo['EsFinDeSemana'] = fechas_unicas['Fecha'].dt.dayofweek.isin([5, 6]).astype(int)
            
            logger.info(f"Dimensión tiempo creada con {len(dim_tiempo)} registros")
            return dim_tiempo
            
        except Exception as e:
            logger.error(f"Error al transformar dimensión tiempo: {str(e)}")
            raise
    
    def transform_dimension_producto(self, df):
        """Transforma los datos para la dimensión producto"""
        try:
            logger.info("Transformando dimensión producto...")
            
            # Obtener productos únicos
            dim_producto = df[['producto', 'categoria']].drop_duplicates()
            dim_producto = dim_producto.rename(columns={
                'producto': 'NombreProducto',
                'categoria': 'Categoria'
            })
            dim_producto = dim_producto.sort_values('NombreProducto').reset_index(drop=True)
            
            # Agregar atributos SCD (Slowly Changing Dimension)
            dim_producto['FechaInicio'] = datetime.now().date()
            dim_producto['FechaFin'] = None
            dim_producto['EsActual'] = 1
            
            logger.info(f"Dimensión producto creada con {len(dim_producto)} registros")
            return dim_producto
            
        except Exception as e:
            logger.error(f"Error al transformar dimensión producto: {str(e)}")
            raise
    
    def transform_dimension_cliente(self, df):
        """Transforma los datos para la dimensión cliente"""
        try:
            logger.info("Transformando dimensión cliente...")
            
            # Obtener clientes únicos
            dim_cliente = df[['cliente', 'ciudad', 'pais']].drop_duplicates()
            dim_cliente = dim_cliente.rename(columns={
                'cliente': 'NombreCliente',
                'ciudad': 'Ciudad',
                'pais': 'Pais'
            })
            dim_cliente = dim_cliente.sort_values('NombreCliente').reset_index(drop=True)
            
            # Agregar atributos SCD
            dim_cliente['FechaInicio'] = datetime.now().date()
            dim_cliente['FechaFin'] = None
            dim_cliente['EsActual'] = 1
            
            logger.info(f"Dimensión cliente creada con {len(dim_cliente)} registros")
            return dim_cliente
            
        except Exception as e:
            logger.error(f"Error al transformar dimensión cliente: {str(e)}")
            raise
    
    def transform_fact_ventas(self, df, dim_tiempo, dim_producto, dim_cliente):
        """Transforma los datos para la tabla de hechos"""
        try:
            logger.info("Transformando tabla de hechos ventas...")
            
            # Preparar el dataframe de hechos
            fact_ventas = df.copy()
            
            # Calcular métricas
            fact_ventas['MontoSubtotal'] = (
                fact_ventas['cantidad'] * fact_ventas['precio_unitario']
            ).round(2)
            
            fact_ventas['MontoDescuento'] = (
                fact_ventas['MontoSubtotal'] * fact_ventas['descuento']
            ).round(2)
            
            fact_ventas['MontoTotal'] = (
                fact_ventas['MontoSubtotal'] - fact_ventas['MontoDescuento']
            ).round(2)
            
            # Renombrar columnas
            fact_ventas = fact_ventas.rename(columns={
                'fecha': 'Fecha',
                'producto': 'NombreProducto',
                'cliente': 'NombreCliente',
                'cantidad': 'Cantidad',
                'precio_unitario': 'PrecioUnitario',
                'descuento': 'Descuento'
            })
            
            # Preparar para join con dimensiones
            fact_ventas['Fecha'] = pd.to_datetime(fact_ventas['Fecha'])
            
            # Merge con dimensión tiempo
            dim_tiempo_temp = dim_tiempo.copy()
            dim_tiempo_temp['TiempoID'] = range(1, len(dim_tiempo_temp) + 1)
            fact_ventas = fact_ventas.merge(
                dim_tiempo_temp[['Fecha', 'TiempoID']], 
                on='Fecha', 
                how='left'
            )
            
            # Merge con dimensión producto
            dim_producto_temp = dim_producto.copy()
            dim_producto_temp['ProductoID'] = range(1, len(dim_producto_temp) + 1)
            fact_ventas = fact_ventas.merge(
                dim_producto_temp[['NombreProducto', 'ProductoID']], 
                on='NombreProducto', 
                how='left'
            )
            
            # Merge con dimensión cliente
            dim_cliente_temp = dim_cliente.copy()
            dim_cliente_temp['ClienteID'] = range(1, len(dim_cliente_temp) + 1)
            fact_ventas = fact_ventas.merge(
                dim_cliente_temp[['NombreCliente', 'ClienteID']], 
                on='NombreCliente', 
                how='left'
            )
            
            # Seleccionar columnas finales
            fact_ventas = fact_ventas[[
                'TiempoID', 'ProductoID', 'ClienteID', 
                'Cantidad', 'PrecioUnitario', 'Descuento',
                'MontoDescuento', 'MontoSubtotal', 'MontoTotal'
            ]]
            
            logger.info(f"Tabla de hechos creada con {len(fact_ventas)} registros")
            
            # Validar integridad referencial
            if fact_ventas['TiempoID'].isnull().any():
                logger.warning("Hay valores nulos en TiempoID")
            if fact_ventas['ProductoID'].isnull().any():
                logger.warning("Hay valores nulos en ProductoID")
            if fact_ventas['ClienteID'].isnull().any():
                logger.warning("Hay valores nulos en ClienteID")
            
            return fact_ventas
            
        except Exception as e:
            logger.error(f"Error al transformar tabla de hechos: {str(e)}")
            raise
    
    def clean_data(self, df):
        """Limpia los datos de entrada"""
        try:
            logger.info("Limpiando datos...")
            
            # Eliminar duplicados
            rows_before = len(df)
            df = df.drop_duplicates()
            rows_removed = rows_before - len(df)
            if rows_removed > 0:
                logger.info(f"Se eliminaron {rows_removed} registros duplicados")
            
            # Manejar valores nulos
            if df.isnull().any().any():
                logger.warning("Se encontraron valores nulos")
                df = df.dropna()
                logger.info(f"Registros después de eliminar nulos: {len(df)}")
            
            # Validar tipos de datos
            df['fecha'] = pd.to_datetime(df['fecha'])
            df['cantidad'] = df['cantidad'].astype(int)
            df['precio_unitario'] = df['precio_unitario'].astype(float)
            df['descuento'] = df['descuento'].astype(float)
            
            logger.info(f"Datos limpios: {len(df)} registros")
            return df
            
        except Exception as e:
            logger.error(f"Error al limpiar datos: {str(e)}")
            raise


if __name__ == "__main__":
    # Ejemplo de uso
    from extract import DataExtractor
    
    # Extraer datos
    extractor = DataExtractor()
    df_raw = extractor.extract_ventas()
    
    # Transformar datos
    transformer = DataTransformer()
    df_clean = transformer.clean_data(df_raw)
    
    # Crear dimensiones
    dim_tiempo = transformer.transform_dimension_tiempo(df_clean)
    dim_producto = transformer.transform_dimension_producto(df_clean)
    dim_cliente = transformer.transform_dimension_cliente(df_clean)
    
    # Crear tabla de hechos
    fact_ventas = transformer.transform_fact_ventas(
        df_clean, dim_tiempo, dim_producto, dim_cliente
    )
    
    print("\n=== RESUMEN DE TRANSFORMACIÓN ===")
    print(f"Dimensión Tiempo: {len(dim_tiempo)} registros")
    print(f"Dimensión Producto: {len(dim_producto)} registros")
    print(f"Dimensión Cliente: {len(dim_cliente)} registros")
    print(f"Tabla de Hechos: {len(fact_ventas)} registros")
