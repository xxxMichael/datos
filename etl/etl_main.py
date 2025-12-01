"""
Script Principal de ETL
Orquesta todo el proceso de Extracción, Transformación y Carga
"""

import logging
from datetime import datetime
from extract import DataExtractor
from transform import DataTransformer
from load import DataLoader
from config import ETL_CONFIG

# Configurar logging
logging.basicConfig(
    level=ETL_CONFIG['log_level'],
    format='%(asctime)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler(f'etl_log_{datetime.now().strftime("%Y%m%d_%H%M%S")}.log'),
        logging.StreamHandler()
    ]
)
logger = logging.getLogger(__name__)


def run_etl_process():
    """Ejecuta el proceso ETL completo"""
    start_time = datetime.now()
    logger.info("=" * 60)
    logger.info("INICIANDO PROCESO ETL")
    logger.info("=" * 60)
    
    try:
        # ====================================
        # FASE 1: EXTRACCIÓN
        # ====================================
        logger.info("\n[FASE 1/3] EXTRACCIÓN DE DATOS")
        logger.info("-" * 60)
        
        extractor = DataExtractor()
        df_raw = extractor.extract_ventas()
        
        # Mostrar información de datos extraídos
        info = extractor.get_data_info(df_raw)
        logger.info("Información de datos extraídos:")
        for key, value in info.items():
            logger.info(f"  {key}: {value}")
        
        # ====================================
        # FASE 2: TRANSFORMACIÓN
        # ====================================
        logger.info("\n[FASE 2/3] TRANSFORMACIÓN DE DATOS")
        logger.info("-" * 60)
        
        transformer = DataTransformer()
        
        # Limpieza de datos
        df_clean = transformer.clean_data(df_raw)
        logger.info(f"Datos limpios: {len(df_clean)} registros")
        
        # Crear dimensiones
        dim_tiempo = transformer.transform_dimension_tiempo(df_clean)
        dim_producto = transformer.transform_dimension_producto(df_clean)
        dim_cliente = transformer.transform_dimension_cliente(df_clean)
        
        # Crear tabla de hechos
        fact_ventas = transformer.transform_fact_ventas(
            df_clean, dim_tiempo, dim_producto, dim_cliente
        )
        
        logger.info("\nResumen de transformación:")
        logger.info(f"  Dimensión Tiempo: {len(dim_tiempo)} registros")
        logger.info(f"  Dimensión Producto: {len(dim_producto)} registros")
        logger.info(f"  Dimensión Cliente: {len(dim_cliente)} registros")
        logger.info(f"  Tabla de Hechos: {len(fact_ventas)} registros")
        
        # ====================================
        # FASE 3: CARGA
        # ====================================
        logger.info("\n[FASE 3/3] CARGA DE DATOS AL DATA WAREHOUSE")
        logger.info("-" * 60)
        
        loader = DataLoader()
        
        try:
            # Conectar a la base de datos
            loader.connect()
            
            # Cargar dimensiones
            logger.info("\nCargando dimensiones...")
            loader.load_dimension_tiempo(dim_tiempo)
            loader.load_dimension_producto(dim_producto)
            loader.load_dimension_cliente(dim_cliente)
            
            # Cargar tabla de hechos
            logger.info("\nCargando tabla de hechos...")
            loader.load_fact_ventas(fact_ventas)
            
            # Verificar calidad de datos
            logger.info("\nVerificando calidad de datos...")
            results = loader.verify_data_quality()
            
            logger.info("\nResumen de carga:")
            for key, value in results.items():
                logger.info(f"  {key}: {value}")
            
        finally:
            loader.disconnect()
        
        # ====================================
        # RESUMEN FINAL
        # ====================================
        end_time = datetime.now()
        duration = (end_time - start_time).total_seconds()
        
        logger.info("\n" + "=" * 60)
        logger.info("PROCESO ETL COMPLETADO EXITOSAMENTE")
        logger.info("=" * 60)
        logger.info(f"Inicio: {start_time.strftime('%Y-%m-%d %H:%M:%S')}")
        logger.info(f"Fin: {end_time.strftime('%Y-%m-%d %H:%M:%S')}")
        logger.info(f"Duración: {duration:.2f} segundos")
        logger.info("=" * 60)
        
        return True
        
    except Exception as e:
        logger.error(f"\n{'='*60}")
        logger.error("ERROR EN EL PROCESO ETL")
        logger.error(f"{'='*60}")
        logger.error(f"Error: {str(e)}", exc_info=True)
        logger.error("=" * 60)
        return False


if __name__ == "__main__":
    success = run_etl_process()
    exit(0 if success else 1)
