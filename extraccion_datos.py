"""
Extracción de Datos de Múltiples Fuentes
=========================================

Este script demuestra cómo extraer datos desde diferentes fuentes:
- Archivos CSV
- APIs (simuladas)
- Bases de datos SQLite

Autor: [Tu nombre]
Fecha: Enero 2026
"""

import csv
import json
import sqlite3
import logging
from typing import List, Dict, Optional

# Configuración de logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


# ============================================================================
# 1. LECTURA DE ARCHIVOS CSV
# ============================================================================

def leer_csv(ruta_archivo: str) -> List[Dict]:
    """
    Lee un archivo CSV y retorna una lista de diccionarios.
    
    Args:
        ruta_archivo (str): Ruta al archivo CSV
        
    Returns:
        List[Dict]: Lista de diccionarios con los datos del CSV
        
    Raises:
        FileNotFoundError: Si el archivo no existe
        csv.Error: Si hay error al procesar el CSV
    """
    datos = []
    
    try:
        with open(ruta_archivo, 'r', encoding='utf-8') as f:
            lector = csv.DictReader(f)
            for fila in lector:
                datos.append(fila)
        
        logger.info(f"CSV leído exitosamente: {len(datos)} registros desde {ruta_archivo}")
        return datos
        
    except FileNotFoundError:
        logger.error(f"Archivo no encontrado: {ruta_archivo}")
        raise
    except csv.Error as e:
        logger.error(f"Error al procesar CSV: {e}")
        raise
    except Exception as e:
        logger.error(f"Error inesperado al leer CSV: {e}")
        raise


def leer_csv_seguro(ruta_archivo: str) -> List[Dict]:
    """
    Versión robusta que maneja errores y retorna lista vacía en caso de fallo.
    
    Args:
        ruta_archivo (str): Ruta al archivo CSV
        
    Returns:
        List[Dict]: Lista de diccionarios o lista vacía si hay error
    """
    try:
        return leer_csv(ruta_archivo)
    except Exception as e:
        logger.warning(f"No se pudo leer el archivo CSV: {e}")
        return []


# ============================================================================
# 2. EXTRACCIÓN DE APIS (SIMULADA Y REAL)
# ============================================================================

def extraer_api_simulada() -> List[Dict]:
    """
    Simula la respuesta de una API REST que devuelve productos.
    
    Returns:
        List[Dict]: Lista de productos con id, nombre y precio
    """
    # Simular respuesta de API
    datos_api = {
        "productos": [
            {"id": 1, "nombre": "Producto A", "precio": 100},
            {"id": 2, "nombre": "Producto B", "precio": 200},
            {"id": 3, "nombre": "Producto C", "precio": 150},
        ]
    }
    
    logger.info(f"API simulada: {len(datos_api['productos'])} productos extraídos")
    return datos_api["productos"]


def extraer_api_real(url: str, timeout: int = 10) -> Optional[Dict]:
    """
    Extrae datos de una API REST real (requiere librería requests).
    
    Args:
        url (str): URL del endpoint de la API
        timeout (int): Tiempo máximo de espera en segundos
        
    Returns:
        Optional[Dict]: Datos JSON de la API o None si hay error
        
    Nota:
        Requiere: pip install requests
    """
    try:
        import requests
        
        response = requests.get(url, timeout=timeout)
        response.raise_for_status()  # Lanza excepción si status != 200
        
        data = response.json()
        logger.info(f"API real: Datos extraídos exitosamente desde {url}")
        return data
        
    except ImportError:
        logger.error("La librería 'requests' no está instalada. Ejecuta: pip install requests")
        return None
    except requests.exceptions.Timeout:
        logger.error(f"Timeout: La API no respondió en {timeout} segundos")
        return None
    except requests.exceptions.ConnectionError:
        logger.error("Error de conexión: No se pudo conectar al servidor")
        return None
    except requests.exceptions.HTTPError as e:
        logger.error(f"Error HTTP: {e}")
        return None
    except ValueError:
        logger.error("Error: La respuesta no es JSON válido")
        return None
    except Exception as e:
        logger.error(f"Error inesperado al extraer de API: {e}")
        return None


# ============================================================================
# 3. CONEXIÓN A BASE DE DATOS SQLITE
# ============================================================================

def conectar_base_datos() -> List[tuple]:
    """
    Crea una base de datos SQLite en memoria, inserta datos y los consulta.
    
    Returns:
        List[tuple]: Lista de tuplas con los resultados de la consulta
    """
    conn = None
    
    try:
        # Conectar a base de datos en memoria
        conn = sqlite3.connect(':memory:')
        cursor = conn.cursor()
        
        # Crear tabla
        cursor.execute('''
            CREATE TABLE ventas (
                id INTEGER PRIMARY KEY,
                producto TEXT NOT NULL,
                cantidad INTEGER NOT NULL,
                fecha TEXT DEFAULT CURRENT_TIMESTAMP
            )
        ''')
        
        # Insertar datos de ejemplo
        cursor.execute("INSERT INTO ventas (id, producto, cantidad) VALUES (1, 'Producto A', 10)")
        cursor.execute("INSERT INTO ventas (id, producto, cantidad) VALUES (2, 'Producto B', 5)")
        cursor.execute("INSERT INTO ventas (id, producto, cantidad) VALUES (3, 'Producto C', 15)")
        
        # Confirmar cambios
        conn.commit()
        
        # Leer datos
        cursor.execute("SELECT * FROM ventas")
        resultados = cursor.fetchall()
        
        logger.info(f"Base de datos: {len(resultados)} ventas encontradas")
        return resultados
        
    except sqlite3.Error as e:
        logger.error(f"Error de base de datos: {e}")
        return []
    finally:
        if conn:
            conn.close()


def conectar_base_datos_persistente(ruta_db: str) -> List[tuple]:
    """
    Conecta a una base de datos SQLite persistente en disco.
    
    Args:
        ruta_db (str): Ruta al archivo de base de datos
        
    Returns:
        List[tuple]: Lista de tuplas con los resultados
    """
    conn = None
    
    try:
        conn = sqlite3.connect(ruta_db)
        cursor = conn.cursor()
        
        # Verificar si la tabla existe, si no, crearla
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS ventas (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                producto TEXT NOT NULL,
                cantidad INTEGER NOT NULL,
                fecha TEXT DEFAULT CURRENT_TIMESTAMP
            )
        ''')
        
        # Consultar datos
        cursor.execute("SELECT * FROM ventas")
        resultados = cursor.fetchall()
        
        logger.info(f"Base de datos persistente ({ruta_db}): {len(resultados)} registros")
        return resultados
        
    except sqlite3.Error as e:
        logger.error(f"Error de base de datos: {e}")
        return []
    finally:
        if conn:
            conn.close()


def insertar_venta_segura(ruta_db: str, producto: str, cantidad: int) -> bool:
    """
    Inserta una venta de forma segura usando consultas parametrizadas.
    
    Args:
        ruta_db (str): Ruta a la base de datos
        producto (str): Nombre del producto
        cantidad (int): Cantidad vendida
        
    Returns:
        bool: True si se insertó correctamente, False en caso contrario
    """
    conn = None
    
    try:
        conn = sqlite3.connect(ruta_db)
        cursor = conn.cursor()
        
        # Consulta parametrizada (previene SQL Injection)
        cursor.execute(
            "INSERT INTO ventas (producto, cantidad) VALUES (?, ?)",
            (producto, cantidad)
        )
        
        conn.commit()
        logger.info(f"Venta insertada: {producto} - {cantidad} unidades")
        return True
        
    except sqlite3.Error as e:
        logger.error(f"Error al insertar venta: {e}")
        return False
    finally:
        if conn:
            conn.close()


# ============================================================================
# FUNCIÓN PRINCIPAL
# ============================================================================

def main():
    """
    Función principal que ejecuta todas las extracciones de datos.
    """
    print("=" * 70)
    print("EXTRACCIÓN DE DATOS DE MÚLTIPLES FUENTES")
    print("=" * 70)
    print()
    
    # 1. Leer CSV
    print("1. Leyendo archivo CSV...")
    print("-" * 70)
    try:
        clientes = leer_csv('clientes.csv')
        print(f"✓ Leídos {len(clientes)} clientes")
        if clientes:
            print(f"  Ejemplo: {clientes[0]}")
    except FileNotFoundError:
        print("✗ Error: No se encontró el archivo 'clientes.csv'")
        print("  Crea un archivo clientes.csv con el siguiente contenido:")
        print("  id,nombre,email,ciudad")
        print("  1,Juan Pérez,juan@email.com,Madrid")
        print("  2,María García,maria@email.com,Barcelona")
    except Exception as e:
        print(f"✗ Error inesperado: {e}")
    
    print()
    
    # 2. Extraer de API simulada
    print("2. Extrayendo datos de API simulada...")
    print("-" * 70)
    productos = extraer_api_simulada()
    print(f"✓ Extraídos {len(productos)} productos")
    if productos:
        print(f"  Ejemplo: {productos[0]}")
    
    print()
    
    # 3. Consultar base de datos
    print("3. Consultando base de datos SQLite...")
    print("-" * 70)
    ventas = conectar_base_datos()
    print(f"✓ Encontradas {len(ventas)} ventas")
    if ventas:
        print(f"  Ejemplo: {ventas[0]}")
    
    print()
    print("=" * 70)
    print("PROCESO COMPLETADO")
    print("=" * 70)


# ============================================================================
# PUNTO DE ENTRADA
# ============================================================================

if __name__ == "__main__":
    main()