-- =============================================
-- Script de Creación de Tabla de Hechos
-- Data Warehouse: DW_Ventas - MySQL
-- =============================================

USE DW_Ventas;

-- =============================================
-- Tabla de Hechos: FactVentas
-- =============================================
DROP TABLE IF EXISTS FactVentas;

CREATE TABLE FactVentas (
    VentaID INT AUTO_INCREMENT PRIMARY KEY,
    TiempoID INT NOT NULL,
    ProductoID INT NOT NULL,
    ClienteID INT NOT NULL,
    Cantidad INT NOT NULL,
    PrecioUnitario DECIMAL(10,2) NOT NULL,
    Descuento DECIMAL(5,2) NOT NULL DEFAULT 0,
    MontoDescuento DECIMAL(10,2) NOT NULL,
    MontoSubtotal DECIMAL(10,2) NOT NULL,
    MontoTotal DECIMAL(10,2) NOT NULL,
    
    -- Claves foráneas
    CONSTRAINT fk_factventas_tiempo 
        FOREIGN KEY (TiempoID) REFERENCES DimTiempo(TiempoID),
    CONSTRAINT fk_factventas_producto 
        FOREIGN KEY (ProductoID) REFERENCES DimProducto(ProductoID),
    CONSTRAINT fk_factventas_cliente 
        FOREIGN KEY (ClienteID) REFERENCES DimCliente(ClienteID),
    
    -- Índices para mejorar el rendimiento
    INDEX idx_tiempoid (TiempoID),
    INDEX idx_productoid (ProductoID),
    INDEX idx_clienteid (ClienteID),
    INDEX idx_tiempo_producto (TiempoID, ProductoID)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

SELECT 'Tabla FactVentas creada exitosamente.' AS Mensaje;

-- =============================================
-- Vista para análisis de ventas
-- =============================================
DROP VIEW IF EXISTS VistaVentas;

CREATE VIEW VistaVentas AS
SELECT 
    fv.VentaID,
    dt.Fecha,
    dt.Anio,
    dt.Trimestre,
    dt.Mes,
    dt.NombreMes,
    dp.NombreProducto,
    dp.Categoria,
    dc.NombreCliente,
    dc.Ciudad,
    dc.Pais,
    fv.Cantidad,
    fv.PrecioUnitario,
    fv.Descuento,
    fv.MontoDescuento,
    fv.MontoSubtotal,
    fv.MontoTotal
FROM FactVentas fv
INNER JOIN DimTiempo dt ON fv.TiempoID = dt.TiempoID
INNER JOIN DimProducto dp ON fv.ProductoID = dp.ProductoID
INNER JOIN DimCliente dc ON fv.ClienteID = dc.ClienteID
WHERE dp.EsActual = 1 AND dc.EsActual = 1;

SELECT 'Vista VistaVentas creada exitosamente.' AS Mensaje;
SELECT 'Data Warehouse completado exitosamente.' AS Mensaje;
