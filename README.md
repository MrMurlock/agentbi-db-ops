# Ops DB - Generador de Datos Simulados para BI

Sistema completo para generar datos empresariales simulados con contexto chileno para análisis de Business Intelligence (BI). Genera datos realistas para un periodo de 2 años (2025-2026) con patrones estacionales, tendencias de crecimiento y anomalías para pruebas de alertas.

## 🌟 Características

### Contexto Chileno
- **16 regiones de Chile** con distribución poblacional realista
- **Comunas auténticas** para cada región
- **RUT chilenos válidos** con algoritmo de verificación
- **Métodos de pago chilenos**: Webpay, MercadoPago, tarjetas locales
- **Transportistas chilenos**: Correos de Chile, Starken, Chilexpress, Bluexpress, etc.
- **Precios en CLP** para productos tecnológicos del mercado chileno
- **Nombres y direcciones** con formato chileno

### Patrones de Datos
- **Estacionalidad chilena**: Picos en verano, fiestas patrias, cyber monday
- **Tendencia de crecimiento**: Aumento mensual del volumen de ventas
- **Anomalías inyectables**: Spikes, drops, días sin ventas para alertas
- **Cálculo de días hábiles**: Considerando fines de semana y feriados chilenos

### Datos Generados
- **Catálogo**: Productos, categorías, proveedores, relaciones
- **Clientes**: Perfiles con RUT, direcciones, datos de contacto
- **Pedidos**: Órdenes de venta con items, pagos, envíos
- **Inventario**: Movimientos de stock, compras, transferencias
- **Fulfillment**: Envíos con tracking, tiempos de entrega

## 📋 Requisitos

- Python 3.14+
- Poetry (para gestión de dependencias)

## 🚀 Instalación

```bash
# Clonar el repositorio
git clone <repo-url>
cd ops_db

# Instalar dependencias con Poetry
poetry install

# O con pip (si prefieres)
pip install -e .
```

## 💻 Uso Básico

### Generación de Datos

```bash
# Generar con configuración por defecto (2025-2026, ~5000 órdenes)
poetry run python -m ops_db.main

# Generar con volumen específico de órdenes
poetry run python -m ops_db.main --orders 1000

# Generar sin anomalías
poetry run python -m ops_db.main --no-anomalies

# Generar con rango de fechas personalizado
poetry run python -m ops_db.main --start-date 2025-01-01 --end-date 2026-12-31

# Generar con ruta de base de datos personalizada
poetry run python -m ops_db.main --db-path custom_database.sqlite
```

### Exportación de Datos

```bash
# Exportar a Excel
poetry run python -m ops_db.main --export-excel

# Exportar a CSV
poetry run python -m ops_db.main --export-csv

# Exportar datos para dashboard BI
poetry run python -m ops_db.main --export-bi

# Exportar reporte resumen
poetry run python -m ops_db.main --export-summary

# Exportar todos los formatos
poetry run python -m ops_db.main --export-all
```

### Configuración Completa

```bash
poetry run python -m ops_db.main \
  --orders 5000 \
  --customers 1500 \
  --products 200 \
  --suppliers 15 \
  --start-date 2025-01-01 \
  --end-date 2026-07-31 \
  --export-all
```

## 📊 Opciones de Línea de Comandos

| Opción | Descripción | Por Defecto |
|--------|-------------|-------------|
| `--db-path` | Ruta del archivo SQLite | `ops_db.sqlite` |
| `--schema-path` | Ruta del esquema SQL | `ops_db/schema.sql` |
| `--start-date` | Fecha inicial (YYYY-MM-DD) | `2025-01-01` |
| `--end-date` | Fecha final (YYYY-MM-DD) | `2026-07-31` |
| `--orders` | Número objetivo de órdenes | `5000` |
| `--customers` | Número objetivo de clientes | `1500` |
| `--products` | Número objetivo de productos | `200` |
| `--suppliers` | Número objetivo de proveedores | `15` |
| `--no-anomalies` | Desactivar inyección de anomalías | `False` |
| `--export-excel` | Exportar a Excel | `False` |
| `--export-csv` | Exportar a CSV | `False` |
| `--export-bi` | Exportar datos BI | `False` |
| `--export-summary` | Exportar resumen | `False` |
| `--export-all` | Exportar todo | `False` |
| `--quiet` | Reducir verbosidad | `False` |

## 📁 Estructura del Proyecto

```
ops_db/
├── src/
│   └── ops_db/
│       ├── __init__.py
│       ├── main.py              # Script principal
│       ├── database.py          # Gestor de base de datos
│       ├── config.py            # Configuración y constantes
│       ├── utils.py             # Utilidades y funciones auxiliares
│       ├── export.py            # Funcionalidad de exportación
│       ├── data/
│       │   ├── __init__.py
│       │   └── chilean_data.py  # Datos contextuales chilenos
│       └── generators/
│           ├── __init__.py
│           ├── catalog_generator.py      # Catálogo de productos
│           ├── customer_generator.py      # Generación de clientes
│           ├── order_generator.py         # Pedidos con patrones
│           ├── inventory_generator.py      # Inventario y stock
│           └── fulfillment_generator.py    # Envíos y fulfillment
├── docs/
│   ├── model.md             # Documentación del modelo
│   └── model.sql            # Esquema PostgreSQL original
├── tests/
│   ├── test_schema.py       # Tests del esquema
│   ├── test_generators.py   # Tests de generadores
│   └── test_chilean_data.py # Tests de datos chilenos
├── pyproject.toml           # Configuración Poetry
└── README.md                # Este archivo
```

## 🔧 Configuración

### Parámetros de Volumen (config.py)

```python
TARGET_ORDERS = 5000          # Órdenes objetivo
TARGET_CUSTOMERS = 1500       # Clientes objetivo  
TARGET_PRODUCTS = 200        # Productos objetivo
TARGET_SUPPLIERS = 15         # Proveedores objetivo
```

### Rangos de Precios (CLP)

```python
PRICE_RANGES = {
    'cpu': (150000, 800000),      # $150K - $800K
    'gpu': (300000, 1500000),     # $300K - $1.5M
    'notebook': (400000, 2500000) # $400K - $2.5M
}
```

### Patrones Estacionales

Los multiplicadores estacionales se basan en el calendario chileno:
- **Verano (Dic-Feb)**: Alto volumen (1.2x - 1.4x)
- **Fiestas Patrias (Sep)**: Pico de ventas (1.5x)
- **Cyber Monday (Nov)**: Promociones (1.2x)
- **Invierno (Jun-Ago)**: Volumen menor (0.8x)

## 📤 Formatos de Exportación

### Excel (`--export-excel`)
Genera `ops_db_export.xlsx` con todas las tablas de la base de datos en hojas separadas.

### CSV (`--export-csv`)
Crea directorio `csv_exports/` con un archivo CSV por tabla:
- `category.csv`
- `product.csv`
- `sales_order.csv`
- etc.

### BI Dashboard (`--export-bi`)
Genera `bi_dashboard_data.xlsx` con vistas específicas para BI:
- **Orders_Summary**: Resumen diario de órdenes
- **Sales_by_Product**: Ventas por producto
- **Sales_by_Region**: Ventas por región chilena
- **Monthly_Sales_Trend**: Tendencia mensual
- **Payment_Methods**: Distribución de métodos de pago
- **Inventory_Status**: Estado del inventario
- **Carrier_Performance**: Rendimiento de transportistas
- **Returns_Analysis**: Análisis de devoluciones
- **Customer_Segmentation**: Segmentación de clientes
- **Product_Margin_Analysis**: Análisis de márgenes
- **Daily_Order_Statistics**: Estadísticas diarias

### Summary Report (`--export-summary`)
Genera `summary_report.xlsx` con métricas ejecutivas:
- **Executive_Summary**: KPIs principales
- **Top_10_Products**: Top 10 productos por revenue
- **Top_10_Customers**: Top 10 clientes por gasto
- **Monthly_Performance**: Performance mensual

## 🧪 Testing

```bash
# Ejecutar todos los tests
poetry run pytest

# Tests específicos
poetry run pytest tests/test_schema.py
poetry run pytest tests/test_chilean_data.py
poetry run pytest tests/test_generators.py

# Con verbosidad
poetry run pytest -v
```

## 📈 Estadísticas Generadas

### Ejemplo de Salida

```
🎉 Data generation completed successfully!
💾 Database created at: ops_db.sqlite
📊 Total orders generated: 305
👥 Total customers: 100
📦 Total products: 20
```

### Distribución de Datos Típica

- **Órdenes**: 1K-10K (configurable)
- **Clientes**: Distribuidos en 16 regiones chilenas
- **Productos**: 7 categorías tecnológicas
- **Proveedores**: 5-15 proveedores tecnológicos
- **Envíos**: 6 transportistas chilenos
- **Métodos de pago**: Webpay (35%), MercadoPago (25%), tarjetas (20%)

## 🔍 Uso Programático

```python
from ops_db import DatabaseManager, DataExporter
from ops_db.generators import (
    CatalogGenerator, CustomerGenerator, OrderGenerator,
    InventoryGenerator, FulfillmentGenerator
)
from datetime import datetime

# Inicializar base de datos
db = DatabaseManager("my_database.sqlite")
db.create_schema("src/ops_db/schema.sql")

# Generar catálogo
catalog_gen = CatalogGenerator(db)
catalog_gen.generate_catalog(supplier_count=10, product_count=50)

# Generar clientes
customer_gen = CustomerGenerator(db)
customer_gen.generate_customers(count=100)

# Generar órdenes
order_gen = OrderGenerator(db)
order_gen.generate_orders_for_period(
    start_date=datetime(2025, 1, 1),
    end_date=datetime(2026, 7, 31),
    target_orders=1000,
    inject_anomalies=True
)

# Exportar datos
exporter = DataExporter(db)
exporter.export_bi_dashboard_data("bi_data.xlsx")
```

## 🛠️ Desarrollo

### Formato de Código

```bash
# Formatear con Black
poetry run black src/ tests/

# Linting con Ruff
poetry run ruff check src/ tests/
```

### Agregar Nuevas Funcionalidades

1. **Nuevos generadores**: Agregar a `src/ops_db/generators/`
2. **Nuevas utilidades**: Agregar a `src/ops_db/utils.py`
3. **Nuevas configuraciones**: Agregar a `src/ops_db/config.py`
4. **Tests**: Agregar a `tests/`

## 📚 Modelo de Datos

El modelo de datos está basado en un sistema ERP completo con:

- **Catálogo de productos**: Categorías jerárquicas, proveedores, precios
- **Gestión de clientes**: Datos personales, direcciones chilenas, RUT
- **Ventas**: Órdenes, items, pagos, envíos
- **Compras**: Órdenes de compra, recepciones de mercadería
- **Inventario**: Stock, movimientos, transferencias
- **Devoluciones**: Proceso de returns completo

Para más detalles ver `docs/model.md` y `docs/model.sql`.

## 🐛 Solución de Problemas

### Error: "UNIQUE constraint failed"
- **Causa**: Colisión en números de orden
- **Solución**: El sistema maneja esto automáticamente, some orders may fail

### Error: "Stock cannot be negative"
- **Causa**: Intento de vender más stock del disponible
- **Solución**: El sistema maneja esto automáticamente, some movements may fail

### Performance lenta
- **Causa**: Volumen muy alto de datos
- **Solución**: Reducir `--orders` o usar batch processing

## 📄 Licencia

Este proyecto fue creado para fines académicos y de investigación.

## 📞 Soporte

Para preguntas o issues:
- Abrir un issue en el repositorio
- Revisar la documentación en `docs/`
- Ejecutar tests para verificar instalación

## 🎯 Casos de Uso

### Análisis de Ventas
```bash
poetry run python -m ops_db.main --orders 5000 --export-bi
```
Genera datos listos para dashboards de ventas mensuales, por región, por producto.

### Pruebas de Alertas
```bash
poetry run python -m ops_db.main --orders 1000 --export-bi
```
Las anomalías inyectadas permiten probar sistemas de alerta de BI.

### Análisis de Inventario
```bash
poetry run python -m ops_db.main --export-bi
```
El archivo BI incluye análisis de stock, márgenes y rotación.

### Segmentación de Clientes
```bash
poetry run python -m ops_db.main --customers 2000 --export-bi
```
Datos para análisis de segmentación y comportamiento de clientes chilenos.
