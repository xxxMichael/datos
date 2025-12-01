# ============================================================
# Script de Prueba de Conexión MySQL
# ============================================================

import mysql.connector
from mysql.connector import Error

print("="*60)
print("  PRUEBA DE CONEXIÓN A MYSQL")
print("="*60)
print()

# Configuración de prueba
config = {
    'host': 'localhost',
    'port': 3306,
    'user': 'root',
    'password': 'root',  # Cambiar por tu contraseña
    'charset': 'utf8mb4'
}

try:
    # Intentar conectar
    print("1. Intentando conectar a MySQL...")
    conn = mysql.connector.connect(**config)
    
    if conn.is_connected():
        print("✓ Conexión exitosa!")
        
        # Obtener información del servidor
        cursor = conn.cursor()
        cursor.execute("SELECT VERSION()")
        version = cursor.fetchone()
        print(f"✓ Versión de MySQL: {version[0]}")
        
        # Verificar si existe la base de datos
        cursor.execute("SHOW DATABASES LIKE 'DW_Ventas'")
        result = cursor.fetchone()
        
        print()
        if result:
            print("✓ Base de datos 'DW_Ventas' encontrada")
            
            # Conectar a la base de datos
            cursor.execute("USE DW_Ventas")
            
            # Listar tablas
            cursor.execute("SHOW TABLES")
            tables = cursor.fetchall()
            
            if tables:
                print("✓ Tablas en DW_Ventas:")
                for table in tables:
                    print(f"  - {table[0]}")
            else:
                print("⚠ La base de datos está vacía")
                print("  Ejecutar los scripts SQL para crear las tablas:")
                print("  1. sql/01_create_database_mysql.sql")
                print("  2. sql/02_create_dimensions_mysql.sql")
                print("  3. sql/03_create_fact_table_mysql.sql")
        else:
            print("⚠ Base de datos 'DW_Ventas' no encontrada")
            print()
            print("Para crear la base de datos, ejecutar:")
            print("  mysql -u root -p < sql/01_create_database_mysql.sql")
            print("  mysql -u root -p < sql/02_create_dimensions_mysql.sql")
            print("  mysql -u root -p < sql/03_create_fact_table_mysql.sql")
        
        cursor.close()
        conn.close()
        
        print()
        print("="*60)
        print("  PRUEBA COMPLETADA EXITOSAMENTE")
        print("="*60)
        print()
        print("Próximos pasos:")
        print("1. Si la base de datos no existe, crear con los scripts SQL")
        print("2. Actualizar credenciales en etl/config.py")
        print("3. Ejecutar: python etl_main.py")
        
except Error as e:
    print(f"✗ Error al conectar a MySQL: {e}")
    print()
    print("Posibles soluciones:")
    print("1. Verificar que MySQL esté instalado y ejecutándose")
    print("2. Verificar usuario y contraseña en este script")
    print("3. Verificar que el puerto 3306 esté disponible")
    print()
    print("Para verificar MySQL:")
    print("  Get-Service -Name 'MySQL*'")
    
except Exception as e:
    print(f"✗ Error inesperado: {e}")

print()
