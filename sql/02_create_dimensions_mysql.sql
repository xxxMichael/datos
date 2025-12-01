-- =============================================
-- Script de Creación de Tablas de Dimensiones
-- Data Warehouse: DW_Ventas - MySQL
-- =============================================

USE DW_Ventas;

-- =============================================
-- Dimensión Tiempo
-- =============================================
DROP TABLE IF EXISTS DimTiempo;

CREATE TABLE DimTiempo (
    TiempoID INT AUTO_INCREMENT PRIMARY KEY,
    Fecha DATE NOT NULL UNIQUE,
    Anio INT NOT NULL,
    Trimestre INT NOT NULL,
    Mes INT NOT NULL,
    NombreMes VARCHAR(20) NOT NULL,
    Semana INT NOT NULL,
    DiaMes INT NOT NULL,
    DiaSemana INT NOT NULL,
    NombreDiaSemana VARCHAR(20) NOT NULL,
    EsFinDeSemana TINYINT(1) NOT NULL,
    INDEX idx_fecha (Fecha),
    INDEX idx_anio_mes (Anio, Mes)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

SELECT 'Tabla DimTiempo creada exitosamente.' AS Mensaje;

-- =============================================
-- Dimensión Producto
-- =============================================
DROP TABLE IF EXISTS DimProducto;

CREATE TABLE DimProducto (
    ProductoID INT AUTO_INCREMENT PRIMARY KEY,
    NombreProducto VARCHAR(100) NOT NULL,
    Categoria VARCHAR(50) NOT NULL,
    FechaInicio DATE NOT NULL DEFAULT (CURRENT_DATE),
    FechaFin DATE NULL,
    EsActual TINYINT(1) NOT NULL DEFAULT 1,
    INDEX idx_categoria (Categoria),
    INDEX idx_es_actual (EsActual)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

SELECT 'Tabla DimProducto creada exitosamente.' AS Mensaje;

-- =============================================
-- Dimensión Cliente
-- =============================================
DROP TABLE IF EXISTS DimCliente;

CREATE TABLE DimCliente (
    ClienteID INT AUTO_INCREMENT PRIMARY KEY,
    NombreCliente VARCHAR(100) NOT NULL,
    Ciudad VARCHAR(50) NOT NULL,
    Pais VARCHAR(50) NOT NULL,
    FechaInicio DATE NOT NULL DEFAULT (CURRENT_DATE),
    FechaFin DATE NULL,
    EsActual TINYINT(1) NOT NULL DEFAULT 1,
    INDEX idx_pais_ciudad (Pais, Ciudad),
    INDEX idx_es_actual (EsActual)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

SELECT 'Tabla DimCliente creada exitosamente.' AS Mensaje;
SELECT 'Todas las dimensiones creadas exitosamente.' AS Mensaje;
