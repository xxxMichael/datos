# 🚀 Cómo Ejecutar el Proyecto BI

## 📋 Orden de Ejecución

### 1️⃣ Configurar la Base de Datos MySQL

Los scripts SQL se encuentran en la carpeta **`sql/`**

```powershell
# Ejecutar los scripts en orden:
mysql -u root -p < sql/01_create_database_mysql.sql
mysql -u root -p < sql/02_create_dimensions_mysql.sql
mysql -u root -p < sql/03_create_fact_table_mysql.sql
```

O desde MySQL CLI:
```sql
source C:/Users/MICHAEL/Documents/Desktop/Unive/BI/datos/sql/01_create_database_mysql.sql;
source C:/Users/MICHAEL/Documents/Desktop/Unive/BI/datos/sql/02_create_dimensions_mysql.sql;
source C:/Users/MICHAEL/Documents/Desktop/Unive/BI/datos/sql/03_create_fact_table_mysql.sql;
```

### 2️⃣ Configurar Credenciales

Editar `etl/config.py` con tus credenciales de MySQL:
```python
DB_CONFIG = {
    'host': 'localhost',
    'port': 3306,
    'database': 'DW_Ventas',
    'user': 'root',        # ← Tu usuario
    'password': 'root',    # ← Tu contraseña
    'charset': 'utf8mb4',
    'use_pure': True
}
```

### 3️⃣ Ejecutar el ETL (Proceso de Carga de Datos)

**⚠️ IMPORTANTE: Ejecutar PRIMERO el ETL**

```powershell
cd etl
python etl_main.py
```

Este proceso:
- ✅ Extrae datos de `data/ventas_raw.csv`
- ✅ Transforma los datos (dimensiones y hechos)
- ✅ Carga 324 registros en DimTiempo
- ✅ Carga 109 productos en DimProducto
- ✅ Carga 83 clientes en DimCliente
- ✅ Carga 130 transacciones en FactVentas

**El ETL debe ejecutarse ANTES del dashboard** porque carga los datos necesarios en la base de datos.

### 4️⃣ Generar el Dashboard (Gráficos)

**Solo después de ejecutar el ETL exitosamente:**

```powershell
cd ..\dashboard
python dashboard_ventas.py
```

Este proceso genera 6 gráficos PNG:
- 📊 `kpis_principales.png` - KPIs principales del negocio
- 📈 `ventas_mensuales.png` - Evolución de ventas por mes
- 🎯 `ventas_categoria.png` - Distribución por categoría de producto
- 🏆 `top_productos.png` - Top 10 productos más vendidos
- 🗺️ `ventas_geograficas.png` - Ventas por ciudad
- 💰 `analisis_descuentos.png` - Impacto de descuentos

## 📁 Estructura del Proyecto

```
├── sql/                          # Scripts SQL para crear la base de datos
│   ├── 01_create_database_mysql.sql
│   ├── 02_create_dimensions_mysql.sql
│   ├── 03_create_fact_table_mysql.sql
│   └── 04_queries_ejemplo_mysql.sql
│
├── data/                         # Datos fuente
│   └── ventas_raw.csv           # 130 transacciones
│
├── etl/                          # Proceso ETL (Ejecutar PRIMERO)
│   ├── config.py                # Configuración de MySQL
│   ├── etl_main.py              # ⭐ Script principal ETL
│   ├── extract.py
│   ├── transform.py
│   └── load.py
│
└── dashboard/                    # Visualizaciones (Ejecutar DESPUÉS)
    ├── dashboard_ventas.py      # ⭐ Generador de gráficos
    └── *.png                    # Gráficos generados
```

## ✅ Checklist de Ejecución

- [ ] MySQL instalado y corriendo
- [ ] Base de datos creada (scripts en `sql/`)
- [ ] Credenciales configuradas en `etl/config.py`
- [ ] **ETL ejecutado** → `python etl/etl_main.py`
- [ ] **Dashboard generado** → `python dashboard/dashboard_ventas.py`
- [ ] Gráficos visualizados en carpeta `dashboard/`

## 🔧 Verificar Conexión

Antes de ejecutar el ETL, puedes probar la conexión:

```powershell
python test_mysql_connection.py
```

## 📊 Ver los Gráficos

Los gráficos PNG se guardan en la carpeta `dashboard/`:

**Opción 1:** Abrir desde VS Code
- Panel izquierdo → carpeta `dashboard` → Click en cualquier `.png`

**Opción 2:** Abrir en explorador de Windows
```powershell
cd dashboard
explorer .
```

## ⚠️ Errores Comunes

### Error: "No such table"
**Causa:** No se ejecutaron los scripts SQL o el ETL no se ha ejecutado.
**Solución:** Ejecutar primero los scripts de `sql/` y luego `etl_main.py`

### Error: "Access denied for user"
**Causa:** Credenciales incorrectas en `etl/config.py`
**Solución:** Verificar usuario y contraseña de MySQL

### Dashboard sin datos o vacío
**Causa:** El ETL no se ejecutó antes del dashboard
**Solución:** Ejecutar `python etl/etl_main.py` primero

## 📖 Documentación Adicional

- **README.md** - Documentación completa del proyecto
- **README_MYSQL.md** - Guía específica de MySQL
- **docs/INSTALACION_MYSQL.md** - Instalación de MySQL paso a paso
- **INICIO_RAPIDO.md** - Guía rápida de inicio

---

**Recuerda:** Siempre ejecutar **ETL primero** → **Dashboard después** 🎯
