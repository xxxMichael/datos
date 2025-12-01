-- =============================================
-- Script de Creación de Base de Datos DW_Ventas
-- Proyecto de Business Intelligence - MySQL
-- =============================================

-- Crear la base de datos si no existe
CREATE DATABASE IF NOT EXISTS DW_Ventas
CHARACTER SET utf8mb4
COLLATE utf8mb4_unicode_ci;

SELECT 'Base de datos DW_Ventas creada/verificada exitosamente.' AS Mensaje;

USE DW_Ventas;

SELECT 'Base de datos DW_Ventas seleccionada.' AS Mensaje;
