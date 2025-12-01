"""
Dashboard de Análisis de Ventas
Visualizaciones y reportes para Business Intelligence - MySQL
"""

import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
import mysql.connector
from mysql.connector import Error
from datetime import datetime
import warnings
warnings.filterwarnings('ignore')

# Configurar estilo de visualizaciones
plt.style.use('seaborn-v0_8-darkgrid')
sns.set_palette("husl")

# Configuración de matplotlib para español
plt.rcParams['font.family'] = 'sans-serif'
plt.rcParams['figure.figsize'] = (12, 6)
plt.rcParams['axes.titlesize'] = 14
plt.rcParams['axes.labelsize'] = 12


class VentasDashboard:
    """Clase para generar dashboard de ventas"""
    
    def __init__(self, host='localhost', database='DW_Ventas', user='root', password='root'):
        self.host = host
        self.database = database
        self.user = user
        self.password = password
        self.conn = None
        
    def connect(self):
        """Conectar a la base de datos MySQL"""
        try:
            self.conn = mysql.connector.connect(
                host=self.host,
                database=self.database,
                user=self.user,
                password=self.password,
                charset='utf8mb4'
            )
            print(f"Conectado a MySQL - Base de datos: {self.database}")
        except Error as e:
            print(f"Error al conectar a MySQL: {str(e)}")
            raise
    
    def disconnect(self):
        """Desconectar de la base de datos"""
        if self.conn:
            self.conn.close()
            print("Conexión cerrada")
    
    def ejecutar_query(self, query):
        """Ejecuta una consulta y retorna un DataFrame"""
        return pd.read_sql(query, self.conn)
    
    def grafico_ventas_mensuales(self):
        """Gráfico de ventas totales por mes"""
        query = """
        SELECT 
            dt.Anio,
            dt.Mes,
            dt.NombreMes,
            SUM(fv.MontoTotal) AS VentaTotal
        FROM FactVentas fv
        INNER JOIN DimTiempo dt ON fv.TiempoID = dt.TiempoID
        GROUP BY dt.Anio, dt.Mes, dt.NombreMes
        ORDER BY dt.Anio, dt.Mes
        """
        df = self.ejecutar_query(query)
        
        plt.figure(figsize=(14, 6))
        
        # Crear etiqueta de mes-año
        df['Periodo'] = df['NombreMes'] + ' ' + df['Anio'].astype(str)
        
        plt.bar(range(len(df)), df['VentaTotal'], color='steelblue', alpha=0.7)
        plt.plot(range(len(df)), df['VentaTotal'], color='red', marker='o', linewidth=2, markersize=6)
        
        plt.xlabel('Periodo')
        plt.ylabel('Ventas (€)')
        plt.title('Evolución de Ventas Mensuales', fontsize=16, fontweight='bold')
        plt.xticks(range(len(df)), df['Periodo'], rotation=45, ha='right')
        plt.grid(axis='y', alpha=0.3)
        plt.tight_layout()
        
        # Agregar valores en las barras
        for i, v in enumerate(df['VentaTotal']):
            plt.text(i, v + max(df['VentaTotal'])*0.01, f'€{v:,.0f}', 
                    ha='center', va='bottom', fontsize=8)
        
        plt.savefig('ventas_mensuales.png', dpi=300, bbox_inches='tight')
        print("✓ Gráfico de ventas mensuales generado")
        plt.close()
    
    def grafico_ventas_categoria(self):
        """Gráfico de ventas por categoría"""
        query = """
        SELECT 
            dp.Categoria,
            SUM(fv.MontoTotal) AS VentaTotal,
            COUNT(fv.VentaID) AS NumeroVentas
        FROM FactVentas fv
        INNER JOIN DimProducto dp ON fv.ProductoID = dp.ProductoID
        WHERE dp.EsActual = 1
        GROUP BY dp.Categoria
        ORDER BY VentaTotal DESC
        """
        df = self.ejecutar_query(query)
        
        fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(16, 6))
        
        # Gráfico de barras
        colors = sns.color_palette("Set2", len(df))
        ax1.barh(df['Categoria'], df['VentaTotal'], color=colors)
        ax1.set_xlabel('Ventas Totales (€)')
        ax1.set_title('Ventas por Categoría de Producto', fontweight='bold')
        ax1.grid(axis='x', alpha=0.3)
        
        # Agregar valores
        for i, v in enumerate(df['VentaTotal']):
            ax1.text(v + max(df['VentaTotal'])*0.01, i, f'€{v:,.0f}', 
                    va='center', fontsize=9)
        
        # Gráfico de pastel
        ax2.pie(df['VentaTotal'], labels=df['Categoria'], autopct='%1.1f%%',
                colors=colors, startangle=90)
        ax2.set_title('Distribución de Ventas por Categoría', fontweight='bold')
        
        plt.tight_layout()
        plt.savefig('ventas_categoria.png', dpi=300, bbox_inches='tight')
        print("✓ Gráfico de ventas por categoría generado")
        plt.close()
    
    def grafico_top_productos(self, top=10):
        """Gráfico de top productos más vendidos"""
        query = f"""
        SELECT 
            dp.NombreProducto,
            SUM(fv.Cantidad) AS UnidadesVendidas,
            SUM(fv.MontoTotal) AS VentaTotal
        FROM FactVentas fv
        INNER JOIN DimProducto dp ON fv.ProductoID = dp.ProductoID
        WHERE dp.EsActual = 1
        GROUP BY dp.NombreProducto
        ORDER BY VentaTotal DESC
        LIMIT {top}
        """
        df = self.ejecutar_query(query)
        
        fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(16, 6))
        
        # Por monto
        ax1.barh(range(len(df)), df['VentaTotal'], color='forestgreen', alpha=0.7)
        ax1.set_yticks(range(len(df)))
        ax1.set_yticklabels(df['NombreProducto'])
        ax1.set_xlabel('Ventas Totales (€)')
        ax1.set_title(f'Top {top} Productos por Ventas', fontweight='bold')
        ax1.grid(axis='x', alpha=0.3)
        
        for i, v in enumerate(df['VentaTotal']):
            ax1.text(v + max(df['VentaTotal'])*0.01, i, f'€{v:,.0f}', 
                    va='center', fontsize=9)
        
        # Por unidades
        ax2.barh(range(len(df)), df['UnidadesVendidas'], color='coral', alpha=0.7)
        ax2.set_yticks(range(len(df)))
        ax2.set_yticklabels(df['NombreProducto'])
        ax2.set_xlabel('Unidades Vendidas')
        ax2.set_title(f'Top {top} Productos por Unidades', fontweight='bold')
        ax2.grid(axis='x', alpha=0.3)
        
        for i, v in enumerate(df['UnidadesVendidas']):
            ax2.text(v + max(df['UnidadesVendidas'])*0.01, i, f'{v:,.0f}', 
                    va='center', fontsize=9)
        
        plt.tight_layout()
        plt.savefig('top_productos.png', dpi=300, bbox_inches='tight')
        print("✓ Gráfico de top productos generado")
        plt.close()
    
    def grafico_ventas_geograficas(self):
        """Gráfico de ventas por ubicación geográfica"""
        query = """
        SELECT 
            dc.Ciudad,
            SUM(fv.MontoTotal) AS VentaTotal,
            COUNT(DISTINCT dc.ClienteID) AS NumeroClientes
        FROM FactVentas fv
        INNER JOIN DimCliente dc ON fv.ClienteID = dc.ClienteID
        WHERE dc.EsActual = 1
        GROUP BY dc.Ciudad
        ORDER BY VentaTotal DESC
        """
        df = self.ejecutar_query(query)
        
        fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(16, 6))
        
        # Top 10 ciudades
        top_10 = df.head(10)
        colors = plt.cm.viridis(range(len(top_10)))
        
        ax1.bar(range(len(top_10)), top_10['VentaTotal'], color=colors, alpha=0.8)
        ax1.set_xticks(range(len(top_10)))
        ax1.set_xticklabels(top_10['Ciudad'], rotation=45, ha='right')
        ax1.set_ylabel('Ventas Totales (€)')
        ax1.set_title('Top 10 Ciudades por Ventas', fontweight='bold')
        ax1.grid(axis='y', alpha=0.3)
        
        for i, v in enumerate(top_10['VentaTotal']):
            ax1.text(i, v + max(top_10['VentaTotal'])*0.01, f'€{v:,.0f}', 
                    ha='center', va='bottom', fontsize=8, rotation=0)
        
        # Scatter plot: Ventas vs Clientes
        ax2.scatter(df['NumeroClientes'], df['VentaTotal'], 
                   s=100, alpha=0.6, c=range(len(df)), cmap='plasma')
        
        for i, ciudad in enumerate(df['Ciudad']):
            if i < 5:  # Etiquetar solo las top 5
                ax2.annotate(ciudad, 
                           (df.iloc[i]['NumeroClientes'], df.iloc[i]['VentaTotal']),
                           fontsize=9, alpha=0.8)
        
        ax2.set_xlabel('Número de Clientes')
        ax2.set_ylabel('Ventas Totales (€)')
        ax2.set_title('Relación Clientes vs Ventas por Ciudad', fontweight='bold')
        ax2.grid(True, alpha=0.3)
        
        plt.tight_layout()
        plt.savefig('ventas_geograficas.png', dpi=300, bbox_inches='tight')
        print("✓ Gráfico de ventas geográficas generado")
        plt.close()
    
    def grafico_analisis_descuentos(self):
        """Análisis del impacto de descuentos"""
        query = """
        SELECT 
            dt.Mes,
            dt.NombreMes,
            SUM(fv.MontoDescuento) AS DescuentoTotal,
            SUM(fv.MontoTotal) AS VentaTotal,
            (SUM(fv.MontoDescuento) * 100.0 / SUM(fv.MontoSubtotal)) AS PorcentajeDescuento
        FROM FactVentas fv
        INNER JOIN DimTiempo dt ON fv.TiempoID = dt.TiempoID
        GROUP BY dt.Mes, dt.NombreMes
        ORDER BY dt.Mes
        """
        df = self.ejecutar_query(query)
        
        fig, (ax1, ax2) = plt.subplots(2, 1, figsize=(14, 10))
        
        # Gráfico 1: Descuentos y Ventas
        x = range(len(df))
        width = 0.35
        
        ax1.bar([i - width/2 for i in x], df['DescuentoTotal'], width, 
               label='Descuentos', color='orange', alpha=0.7)
        ax1.bar([i + width/2 for i in x], df['VentaTotal'], width, 
               label='Ventas', color='green', alpha=0.7)
        
        ax1.set_xlabel('Mes')
        ax1.set_ylabel('Monto (€)')
        ax1.set_title('Comparación Descuentos vs Ventas por Mes', fontweight='bold')
        ax1.set_xticks(x)
        ax1.set_xticklabels(df['NombreMes'], rotation=45, ha='right')
        ax1.legend()
        ax1.grid(axis='y', alpha=0.3)
        
        # Gráfico 2: Porcentaje de descuento
        ax2.plot(x, df['PorcentajeDescuento'], marker='o', linewidth=2, 
                color='red', markersize=8)
        ax2.fill_between(x, df['PorcentajeDescuento'], alpha=0.3, color='red')
        ax2.set_xlabel('Mes')
        ax2.set_ylabel('Porcentaje de Descuento (%)')
        ax2.set_title('Evolución del Porcentaje de Descuento', fontweight='bold')
        ax2.set_xticks(x)
        ax2.set_xticklabels(df['NombreMes'], rotation=45, ha='right')
        ax2.grid(True, alpha=0.3)
        
        # Agregar valores
        for i, v in enumerate(df['PorcentajeDescuento']):
            ax2.text(i, v + 0.2, f'{v:.1f}%', ha='center', va='bottom', fontsize=9)
        
        plt.tight_layout()
        plt.savefig('analisis_descuentos.png', dpi=300, bbox_inches='tight')
        print("✓ Gráfico de análisis de descuentos generado")
        plt.close()
    
    def generar_reporte_kpis(self):
        """Genera un reporte con los KPIs principales"""
        queries = {
            'ventas_totales': "SELECT SUM(MontoTotal) FROM FactVentas",
            'num_transacciones': "SELECT COUNT(*) FROM FactVentas",
            'ticket_promedio': "SELECT AVG(MontoTotal) FROM FactVentas",
            'num_productos': "SELECT COUNT(*) FROM DimProducto WHERE EsActual = 1",
            'num_clientes': "SELECT COUNT(*) FROM DimCliente WHERE EsActual = 1",
            'descuento_promedio': "SELECT AVG(Descuento * 100) FROM FactVentas"
        }
        
        kpis = {}
        for nombre, query in queries.items():
            resultado = pd.read_sql(query, self.conn).iloc[0, 0]
            kpis[nombre] = resultado
        
        # Crear visualización de KPIs
        fig, axes = plt.subplots(2, 3, figsize=(16, 8))
        fig.suptitle('Dashboard de KPIs - Métricas Principales', 
                    fontsize=18, fontweight='bold')
        
        kpi_info = [
            ('Ventas Totales', f"€{kpis['ventas_totales']:,.2f}", 'green'),
            ('Transacciones', f"{int(kpis['num_transacciones']):,}", 'blue'),
            ('Ticket Promedio', f"€{kpis['ticket_promedio']:,.2f}", 'orange'),
            ('Productos', f"{int(kpis['num_productos']):,}", 'purple'),
            ('Clientes', f"{int(kpis['num_clientes']):,}", 'red'),
            ('Descuento Promedio', f"{kpis['descuento_promedio']:.2f}%", 'brown')
        ]
        
        for ax, (titulo, valor, color) in zip(axes.flatten(), kpi_info):
            ax.text(0.5, 0.6, valor, ha='center', va='center', 
                   fontsize=28, fontweight='bold', color=color)
            ax.text(0.5, 0.3, titulo, ha='center', va='center', 
                   fontsize=14, color='gray')
            ax.set_xlim(0, 1)
            ax.set_ylim(0, 1)
            ax.axis('off')
            
            # Agregar borde
            rect = plt.Rectangle((0.05, 0.1), 0.9, 0.8, fill=False, 
                                edgecolor=color, linewidth=3)
            ax.add_patch(rect)
        
        plt.tight_layout()
        plt.savefig('kpis_principales.png', dpi=300, bbox_inches='tight')
        print("✓ Reporte de KPIs generado: kpis_principales.png")
        plt.close()
        
        return kpis
    
    def generar_dashboard_completo(self):
        """Genera todos los gráficos del dashboard"""
        print("\n" + "="*60)
        print("GENERANDO DASHBOARD DE ANÁLISIS DE VENTAS")
        print("="*60 + "\n")
        
        try:
            self.connect()
            
            # Generar todos los gráficos
            self.generar_reporte_kpis()
            self.grafico_ventas_mensuales()
            self.grafico_ventas_categoria()
            self.grafico_top_productos()
            self.grafico_ventas_geograficas()
            self.grafico_analisis_descuentos()
            
            print("\n" + "="*60)
            print("✓ DASHBOARD GENERADO EXITOSAMENTE")
            print("  Los gráficos se han guardado en:")
            print("  C:\\Users\\MICHAEL\\Documents\\Desktop\\Unive\\BI\\datos\\dashboard\\")
            print("="*60)
            
        except Exception as e:
            print(f"\n✗ Error al generar dashboard: {str(e)}")
            raise
        finally:
            self.disconnect()


if __name__ == "__main__":
    dashboard = VentasDashboard()
    dashboard.generar_dashboard_completo()
