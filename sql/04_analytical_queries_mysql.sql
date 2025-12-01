-- =============================================
-- Consultas Analíticas para el Data Warehouse
-- MySQL Version
-- =============================================

USE DW_Ventas;

-- =============================================
-- 1. Ventas Totales por Año y Mes
-- =============================================
SELECT 
    dt.Anio,
    dt.NombreMes,
    SUM(fv.MontoTotal) AS VentaTotal,
    SUM(fv.Cantidad) AS UnidadesVendidas,
    COUNT(DISTINCT fv.ClienteID) AS ClientesUnicos
FROM FactVentas fv
INNER JOIN DimTiempo dt ON fv.TiempoID = dt.TiempoID
GROUP BY dt.Anio, dt.Mes, dt.NombreMes
ORDER BY dt.Anio, dt.Mes;

-- =============================================
-- 2. Top 10 Productos Más Vendidos
-- =============================================
SELECT 
    dp.NombreProducto,
    dp.Categoria,
    SUM(fv.Cantidad) AS UnidadesVendidas,
    SUM(fv.MontoTotal) AS VentaTotal,
    AVG(fv.PrecioUnitario) AS PrecioPromedio
FROM FactVentas fv
INNER JOIN DimProducto dp ON fv.ProductoID = dp.ProductoID
WHERE dp.EsActual = 1
GROUP BY dp.NombreProducto, dp.Categoria
ORDER BY VentaTotal DESC
LIMIT 10;

-- =============================================
-- 3. Ventas por Categoría de Producto
-- =============================================
SELECT 
    dp.Categoria,
    COUNT(DISTINCT fv.VentaID) AS NumeroVentas,
    SUM(fv.Cantidad) AS UnidadesVendidas,
    SUM(fv.MontoTotal) AS VentaTotal,
    AVG(fv.MontoTotal) AS PromedioVenta
FROM FactVentas fv
INNER JOIN DimProducto dp ON fv.ProductoID = dp.ProductoID
WHERE dp.EsActual = 1
GROUP BY dp.Categoria
ORDER BY VentaTotal DESC;

-- =============================================
-- 4. Análisis de Clientes por País y Ciudad
-- =============================================
SELECT 
    dc.Pais,
    dc.Ciudad,
    COUNT(DISTINCT dc.ClienteID) AS NumeroClientes,
    SUM(fv.MontoTotal) AS VentaTotal,
    AVG(fv.MontoTotal) AS PromedioVenta
FROM FactVentas fv
INNER JOIN DimCliente dc ON fv.ClienteID = dc.ClienteID
WHERE dc.EsActual = 1
GROUP BY dc.Pais, dc.Ciudad
ORDER BY VentaTotal DESC;

-- =============================================
-- 5. Análisis de Descuentos
-- =============================================
SELECT 
    dt.Anio,
    dt.Trimestre,
    SUM(fv.MontoDescuento) AS DescuentoTotal,
    SUM(fv.MontoSubtotal) AS SubtotalTotal,
    SUM(fv.MontoTotal) AS VentaTotal,
    (SUM(fv.MontoDescuento) * 100.0 / SUM(fv.MontoSubtotal)) AS PorcentajeDescuento
FROM FactVentas fv
INNER JOIN DimTiempo dt ON fv.TiempoID = dt.TiempoID
GROUP BY dt.Anio, dt.Trimestre
ORDER BY dt.Anio, dt.Trimestre;

-- =============================================
-- 6. Top 10 Clientes por Monto Total
-- =============================================
SELECT 
    dc.NombreCliente,
    dc.Ciudad,
    dc.Pais,
    COUNT(fv.VentaID) AS NumeroCompras,
    SUM(fv.MontoTotal) AS MontoTotal,
    AVG(fv.MontoTotal) AS PromedioCompra
FROM FactVentas fv
INNER JOIN DimCliente dc ON fv.ClienteID = dc.ClienteID
WHERE dc.EsActual = 1
GROUP BY dc.NombreCliente, dc.Ciudad, dc.Pais
ORDER BY MontoTotal DESC
LIMIT 10;

-- =============================================
-- 7. Comparación de Ventas Trimestre vs Trimestre
-- =============================================
SELECT 
    dt.Anio,
    dt.Trimestre,
    SUM(fv.MontoTotal) AS VentaTotal,
    LAG(SUM(fv.MontoTotal)) OVER (ORDER BY dt.Anio, dt.Trimestre) AS VentaTrimestreAnterior,
    (SUM(fv.MontoTotal) - LAG(SUM(fv.MontoTotal)) OVER (ORDER BY dt.Anio, dt.Trimestre)) AS DiferenciaVentas,
    CASE 
        WHEN LAG(SUM(fv.MontoTotal)) OVER (ORDER BY dt.Anio, dt.Trimestre) IS NULL THEN NULL
        ELSE ((SUM(fv.MontoTotal) - LAG(SUM(fv.MontoTotal)) OVER (ORDER BY dt.Anio, dt.Trimestre)) * 100.0 / 
              LAG(SUM(fv.MontoTotal)) OVER (ORDER BY dt.Anio, dt.Trimestre))
    END AS PorcentajeCrecimiento
FROM FactVentas fv
INNER JOIN DimTiempo dt ON fv.TiempoID = dt.TiempoID
GROUP BY dt.Anio, dt.Trimestre
ORDER BY dt.Anio, dt.Trimestre;

-- =============================================
-- 8. Análisis de Ventas por Día de la Semana
-- =============================================
SELECT 
    dt.NombreDiaSemana,
    dt.DiaSemana,
    COUNT(fv.VentaID) AS NumeroVentas,
    SUM(fv.MontoTotal) AS VentaTotal,
    AVG(fv.MontoTotal) AS PromedioVenta
FROM FactVentas fv
INNER JOIN DimTiempo dt ON fv.TiempoID = dt.TiempoID
GROUP BY dt.NombreDiaSemana, dt.DiaSemana
ORDER BY dt.DiaSemana;
