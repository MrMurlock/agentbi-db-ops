"""Configuration constants for data generation."""

from datetime import datetime, timedelta
from typing import Dict, List

# ============================================================
# DATE RANGE CONFIGURATION
# ============================================================

START_DATE = datetime(2025, 1, 1)
END_DATE = datetime(2026, 7, 31)
TOTAL_DAYS = (END_DATE - START_DATE).days

# ============================================================
# DATA VOLUME CONFIGURATION
# ============================================================

TARGET_ORDERS = 5000  # Target number of orders (1K-10K range)
TARGET_CUSTOMERS = 1500  # Number of customers to generate
TARGET_PRODUCTS = 200  # Number of products to generate
TARGET_SUPPLIERS = 15  # Number of suppliers to generate

# ============================================================
# PRICE RANGES (CLP)
# ============================================================

PRICE_RANGES = {
    'cpu': (150000, 800000),      # $150K - $800K CLP
    'gpu': (300000, 1500000),     # $300K - $1.5M CLP
    'ram': (25000, 150000),       # $25K - $150K CLP
    'storage': (30000, 300000),   # $30K - $300K CLP
    'mouse': (8000, 80000),       # $8K - $80K CLP
    'keyboard': (15000, 200000),  # $15K - $200K CLP
    'notebook': (400000, 2500000) # $400K - $2.5M CLP
}

COST_MARGIN = 0.65  # Cost is typically 65% of price

# ============================================================
# ORDER CONFIGURATION
# ============================================================

ORDER_ITEM_QUANTITY_RANGE = (1, 5)  # Items per order line
ORDER_ITEMS_RANGE = (1, 4)  # Number of different items per order

DISCOUNT_PROBABILITY = 0.15  # 15% of orders have discounts
DISCOUNT_RANGE = (0.05, 0.20)  # 5% - 20% discount

SHIPPING_COST_RANGE = (5000, 15000)  # CLP
FREE_SHIPPING_THRESHOLD = 80000  # CLP

# ============================================================
# PAYMENT METHOD DISTRIBUTION (Chilean context)
# ============================================================

PAYMENT_METHODS = {
    'WEBPAY': 0.35,        # 35% - Most common online payment
    'MERCADOPAGO': 0.25,   # 25% - Very popular
    'CREDIT_CARD': 0.20,   # 20% - Traditional
    'DEBIT_CARD': 0.10,    # 10%
    'BANK_TRANSFER': 0.05, # 5%
    'CASH': 0.03,          # 3% - Mostly in-store
    'OTHER': 0.02          # 2%
}

# ============================================================
# ORDER CHANNEL DISTRIBUTION
# ============================================================

ORDER_CHANNELS = {
    'ONLINE': 0.75,  # 75% online
    'STORE': 0.25    # 25% in-store
}

# ============================================================
# INVENTORY CONFIGURATION
# ============================================================

INITIAL_STOCK_RANGE = (10, 100)  # Initial stock per product
REORDER_POINT = 15  # Reorder when stock falls below this
REORDER_QUANTITY = (20, 50)  # Quantity to reorder

LEAD_TIME_DAYS_RANGE = (3, 14)  # Supplier lead time in days

# ============================================================
# RETURNS CONFIGURATION
# ============================================================

RETURN_PROBABILITY = 0.03  # 3% of orders have returns
RETURN_REASON_PROBABILITY = {
    'Defectuoso': 0.40,
    'No cumple expectativas': 0.25,
    'Pedido equivocado': 0.20,
    'Cambio de opinión': 0.15
}

RETURN_CONDITION_PROBABILITY = {
    'NEW': 0.30,
    'USED': 0.40,
    'DAMAGED': 0.20,
    'DEFECTIVE': 0.10
}

# ============================================================
# SHIPPING CONFIGURATION (Chilean carriers)
# ============================================================

CHILEAN_CARRIERS = [
    'Correos de Chile',
    'Starken',
    'Bluexpress',
    'Chilexpress',
    'FedEx Chile',
    'DHL Chile'
]

DELIVERY_TIME_DAYS = {
    'Santiago': (1, 2),
    'Valparaíso': (2, 3),
    'Concepción': (2, 4),
    'La Serena': (2, 4),
    'Temuco': (3, 5),
    'Antofagasta': (3, 5),
    'Other': (4, 7)
}

# ============================================================
# SEASONAL PATTERNS (Chilean context)
# ============================================================

# Chilean seasonal multipliers (base = 1.0)
SEASONAL_MULTIPLIERS = {
    # Summer (Dec-Feb): High sales
    12: 1.3,  # December
    1: 1.4,   # January
    2: 1.2,   # February
    
    # Autumn (Mar-May): Moderate
    3: 1.0,   # March
    4: 0.9,   # April
    5: 0.9,   # May
    
    # Winter (Jun-Aug): Lower sales
    6: 0.8,   # June
    7: 0.8,   # July
    8: 0.9,   # August
    
    # Spring (Sep-Nov): Recovery
    9: 1.0,   # September (Fiestas Patrias)
    10: 1.1,  # October
    11: 1.2   # November (Black Friday, Cyber Monday)
}

# Chilean holidays (month, day)
CHILEAN_HOLIDAYS = [
    (1, 1),    # Año Nuevo
    (3, 29),   # Viernes Santo
    (3, 30),   # Sábado Santo
    (5, 1),    # Día del Trabajo
    (5, 21),   # Día de las Glorias Navales
    (6, 2),    # Día de San Pedro y San Pablo
    (7, 16),   # Virgen del Carmen
    (8, 15),   # Asunción de la Virgen
    (9, 18),   # Fiestas Patrias
    (9, 19),   # Día de las Glorias del Ejército
    (10, 12),  # Día de la Raza
    (11, 1),   # Día de Todos los Santos
    (12, 8),   # Inmaculada Concepción
    (12, 25),  # Navidad
]

# Holiday sales multiplier
HOLIDAY_MULTIPLIER = 1.5

# ============================================================
# GROWTH CONFIGURATION
# ============================================================

GROWTH_RATE = 0.02  # 2% monthly growth rate

# ============================================================
# ANOMALY CONFIGURATION
# ============================================================

ANOMALY_PROBABILITY = 0.02  # 2% chance of anomaly per month

ANOMALY_TYPES = {
    'spike': {
        'probability': 0.6,
        'multiplier_range': (2.0, 3.0),
        'duration_days': (1, 3)
    },
    'drop': {
        'probability': 0.3,
        'multiplier_range': (0.3, 0.5),
        'duration_days': (2, 5)
    },
    'zero': {
        'probability': 0.1,
        'multiplier_range': (0.0, 0.1),
        'duration_days': (1, 2)
    }
}

# ============================================================
# WAREHOUSE CONFIGURATION
# ============================================================

WAREHOUSES = [
    {
        'code': 'CENTRAL',
        'name': 'Bodega Central Santiago',
        'type': 'WAREHOUSE',
        'is_primary': True
    },
    {
        'code': 'STORE-SCL',
        'name': 'Tienda Santiago Centro',
        'type': 'STORE',
        'is_primary': False
    },
    {
        'code': 'STORE-VIA',
        'name': 'Tienda Viña del Mar',
        'type': 'STORE',
        'is_primary': False
    },
    {
        'code': 'STORE-CON',
        'name': 'Tienda Concepción',
        'type': 'STORE',
        'is_primary': False
    }
]

# ============================================================
# PRODUCT CATEGORIES (Chilean tech market)
# ============================================================

CATEGORY_MAPPING = {
    'CPU': 'cpu',
    'GPU': 'gpu', 
    'RAM': 'ram',
    'Storage': 'storage',
    'Mouse': 'mouse',
    'Teclado': 'keyboard',
    'Notebook': 'notebook'
}

# ============================================================
# CHILEAN BRANDS
# ============================================================

CHILEAN_TECH_BRANDS = {
    'cpu': ['Intel', 'AMD'],
    'gpu': ['NVIDIA', 'AMD', 'ASUS', 'MSI'],
    'ram': ['Kingston', 'Corsair', 'Crucial', 'G.Skill'],
    'storage': ['Samsung', 'Western Digital', 'Seagate', 'Kingston'],
    'mouse': ['Logitech', 'Razer', 'Corsair', 'Redragon'],
    'keyboard': ['Logitech', 'Razer', 'Corsair', 'Keychron'],
    'notebook': ['Lenovo', 'HP', 'Dell', 'ASUS', 'Acer', 'Apple']
}

# ============================================================
# TAX CONFIGURATION
# ============================================================

DEFAULT_TAX_RATE = 0.19  # 19% IVA in Chile

# ============================================================
# VALIDATION CONFIGURATION
# ============================================================

MAX_RETRIES = 3
BATCH_SIZE = 1000
VALIDATION_SAMPLE_SIZE = 100  # Number of records to sample for validation
