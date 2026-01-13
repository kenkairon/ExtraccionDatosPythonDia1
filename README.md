# Extracción de Datos de Múltiples Fuentes en Python


| Autor            | Fecha        | Día |
|------------------|--------------|----------|
| **Carlos Vásquez** |13 Enero 2026 | 1| 

## Descripción

Este proyecto demuestra cómo extraer y procesar datos desde tres fuentes diferentes: archivos CSV, APIs (simuladas) y bases de datos SQLite. Es ideal para aprender los fundamentos de ETL (Extract, Transform, Load) y trabajar con diferentes formatos de datos.

## Características

- **Lectura de archivos CSV**: Extrae datos estructurados desde archivos planos
- **Simulación de API REST**: Maneja datos en formato JSON como si vinieran de una API
- **Conexión a SQLite**: Interactúa con bases de datos relacionales

## Requisitos Previos

- Python 3.6 o superior
- Conocimiento básico de Python
- Familiaridad con archivos y bases de datos
- Comprensión de conceptos HTTP

## Instalación

Las bibliotecas utilizadas son parte de la librería estándar de Python, por lo que no necesitas instalar dependencias adicionales:

```bash
# Clona o descarga el proyecto
git clone <tu-repositorio>
cd extraccion-datos-multiples-fuentes
```

## Estructura del Proyecto

```
proyecto/
│
├── README.md
├── extraccion_datos.py
└── clientes.csv (archivo de ejemplo)
```

## Paso a Paso

### 1. Lectura de Datos desde CSV

**Objetivo**: Leer un archivo CSV y convertirlo en una lista de diccionarios.

**Código**:
```python
import csv

def leer_csv(ruta_archivo):
    datos = []
    with open(ruta_archivo, 'r') as f:
        lector = csv.DictReader(f)
        for fila in lector:
            datos.append(fila)
    return datos

# Uso
clientes = leer_csv('clientes.csv')
print(f"Leídos {len(clientes)} clientes")
```

**Explicación**:
- `csv.DictReader()`: Lee cada fila del CSV como un diccionario donde las claves son los encabezados
- `with open()`: Abre el archivo de forma segura (se cierra automáticamente)
- Retorna una lista con todos los registros

**Ejemplo de archivo `clientes.csv`**:
```csv
id,nombre,email,ciudad
1,Juan Pérez,juan@email.com,Madrid
2,María García,maria@email.com,Barcelona
3,Carlos López,carlos@email.com,Valencia
```

### 2. Extracción desde API (Simulada)

**Objetivo**: Simular la respuesta de una API REST que devuelve datos en formato JSON.

**Código**:
```python
import json

def extraer_api_simulada():
    # Simular respuesta de API
    datos_api = {
        "productos": [
            {"id": 1, "nombre": "Producto A", "precio": 100},
            {"id": 2, "nombre": "Producto B", "precio": 200}
        ]
    }
    return datos_api["productos"]

productos = extraer_api_simulada()
print(f"Extraídos {len(productos)} productos")
```

**Explicación**:
- Se simula una estructura JSON típica de APIs
- En producción, usarías `requests.get()` para obtener datos reales
- Retorna directamente la lista de productos

**Extensión con API real** (requiere `pip install requests`):
```python
import requests

def extraer_api_real(url):
    try:
        response = requests.get(url, timeout=10)
        response.raise_for_status()
        return response.json()
    except requests.exceptions.RequestException as e:
        print(f"Error al conectar con la API: {e}")
        return None
```

### 3. Conexión a Base de Datos SQLite

**Objetivo**: Crear, poblar y consultar una base de datos SQLite en memoria.

**Código**:
```python
import sqlite3

def conectar_base_datos():
    conn = sqlite3.connect(':memory:')  # Base temporal
    cursor = conn.cursor()
    
    # Crear tabla
    cursor.execute('''
        CREATE TABLE ventas (
            id INTEGER PRIMARY KEY,
            producto TEXT,
            cantidad INTEGER
        )
    ''')
    
    # Insertar datos de ejemplo
    cursor.execute("INSERT INTO ventas VALUES (1, 'Producto A', 10)")
    cursor.execute("INSERT INTO ventas VALUES (2, 'Producto B', 5)")
    
    # Leer datos
    cursor.execute("SELECT * FROM ventas")
    resultados = cursor.fetchall()
    
    conn.close()
    return resultados

ventas = conectar_base_datos()
print(f"Encontradas {len(ventas)} ventas")
```

**Explicación**:
- `:memory:`: Crea una BD temporal que se destruye al cerrar la conexión
- `cursor.execute()`: Ejecuta comandos SQL
- `fetchall()`: Recupera todos los resultados de la consulta
- Siempre cierra la conexión con `conn.close()`

**Para usar una base de datos persistente**:
```python
conn = sqlite3.connect('mi_base_datos.db')  # Crea archivo en disco
```

## Uso Completo

Crea un archivo `main.py` con el código completo:

```python
import csv
import json
import sqlite3

# [Incluye todas las funciones anteriores]

if __name__ == "__main__":
    # 1. Leer CSV
    try:
        clientes = leer_csv('clientes.csv')
        print(f"✓ Leídos {len(clientes)} clientes")
    except FileNotFoundError:
        print("✗ Error: No se encontró el archivo clientes.csv")
    
    # 2. Extraer API
    productos = extraer_api_simulada()
    print(f"✓ Extraídos {len(productos)} productos")
    
    # 3. Consultar BD
    ventas = conectar_base_datos()
    print(f"✓ Encontradas {len(ventas)} ventas")
```

Ejecuta:
```bash
python main.py
```

## Consideraciones de Seguridad

### Al conectar con Bases de Datos:

1. **Nunca hardcodees credenciales**:
```python
# ✗ MAL
conn = sqlite3.connect('db.sqlite', password='12345')

# ✓ BIEN - Usa variables de entorno
import os
password = os.getenv('DB_PASSWORD')
```

2. **Usa consultas parametrizadas** (previene inyección SQL):
```python
# ✗ MAL - Vulnerable a SQL Injection
cursor.execute(f"SELECT * FROM users WHERE id = {user_id}")

# ✓ BIEN
cursor.execute("SELECT * FROM users WHERE id = ?", (user_id,))
```

3. **Manejo de errores**:
```python
try:
    conn = sqlite3.connect('database.db')
except sqlite3.Error as e:
    print(f"Error de base de datos: {e}")
finally:
    if conn:
        conn.close()
```

### Al trabajar con APIs:

1. **Usa HTTPS siempre**
2. **Valida certificados SSL**
3. **Implementa timeouts**:
```python
response = requests.get(url, timeout=5)
```

4. **Valida respuestas**:
```python
def extraer_api_segura(url):
    try:
        response = requests.get(url, timeout=10)
        response.raise_for_status()  # Lanza excepción si status != 200
        
        data = response.json()
        
        # Validar estructura esperada
        if not isinstance(data, dict) or 'productos' not in data:
            raise ValueError("Respuesta con formato inválido")
            
        return data['productos']
        
    except requests.exceptions.Timeout:
        print("Error: Tiempo de espera agotado")
    except requests.exceptions.ConnectionError:
        print("Error: No se pudo conectar al servidor")
    except ValueError as e:
        print(f"Error de validación: {e}")
    
    return None
```

5. **Protege API Keys**:
```python
import os

API_KEY = os.getenv('API_KEY')
headers = {'Authorization': f'Bearer {API_KEY}'}
```

## Manejo de Errores - Mejores Prácticas

```python
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

def leer_csv_robusto(ruta_archivo):
    try:
        datos = []
        with open(ruta_archivo, 'r', encoding='utf-8') as f:
            lector = csv.DictReader(f)
            for fila in lector:
                datos.append(fila)
        logger.info(f"CSV leído exitosamente: {len(datos)} registros")
        return datos
        
    except FileNotFoundError:
        logger.error(f"Archivo no encontrado: {ruta_archivo}")
        return []
    except csv.Error as e:
        logger.error(f"Error al procesar CSV: {e}")
        return []
    except Exception as e:
        logger.error(f"Error inesperado: {e}")
        return []
```

## Licencia

MIT License - Libre uso educativo

---

**Nota**: Este código es con fines educativos. En producción, considera usar frameworks como Pandas para manipulación de datos y SQLAlchemy para bases de datos.

## Test del curso
![test](test.png)