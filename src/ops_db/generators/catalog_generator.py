"""Catalog data generator for products, categories, and suppliers."""

import random
from typing import List, Dict, Any
from datetime import datetime

from ops_db.config import (
    PRICE_RANGES, COST_MARGIN, CHILEAN_TECH_BRANDS, 
    CATEGORY_MAPPING, LEAD_TIME_DAYS_RANGE, DEFAULT_TAX_RATE
)
from ops_db.data import get_random_company_name, generate_chilean_rut, get_chilean_phone_number
from ops_db.utils import weighted_choice


class CatalogGenerator:
    """Generates product catalog data including categories, products, and suppliers."""

    def __init__(self, db_manager):
        """Initialize catalog generator.

        Args:
            db_manager: Database manager instance
        """
        self.db = db_manager
        self.category_map = {}  # Maps category name to database ID
        self.product_map = {}   # Maps product SKU to database ID
        self.supplier_map = {}  # Maps supplier name to database ID

    def generate_suppliers(self, count: int = 15) -> List[int]:
        """Generate supplier records.

        Args:
            count: Number of suppliers to generate

        Returns:
            List of supplier IDs
        """
        suppliers = []
        
        for i in range(count):
            company_name = get_random_company_name(tech_related=True)
            tax_id = generate_chilean_rut()
            
            supplier = {
                'name': company_name,
                'tax_id': tax_id,
                'email': f"contacto@{company_name.lower().replace(' ', '')}.cl",
                'phone': get_chilean_phone_number(),
                'status': 1,  # Active
                'created_at': datetime.now().isoformat()
            }
            suppliers.append(supplier)
        
        # Insert suppliers
        self.db.execute_batch_insert(
            'supplier',
            ['name', 'tax_id', 'email', 'phone', 'status', 'created_at'],
            suppliers
        )
        
        # Fetch and map supplier IDs
        result = self.db.execute_query("SELECT id, name FROM supplier", fetch=True)
        for row in result:
            self.supplier_map[row['name']] = row['id']
        
        return list(self.supplier_map.values())

    def generate_products(self, count: int = 200) -> List[int]:
        """Generate product records.

        Args:
            count: Number of products to generate

        Returns:
            List of product IDs
        """
        products = []
        
        # Get category IDs
        categories = self.db.execute_query(
            "SELECT id, name FROM category WHERE parent_id IS NOT NULL",
            fetch=True
        )
        
        if not categories:
            raise ValueError("No subcategories found. Run seed data first.")
        
        category_ids = [row['id'] for row in categories]
        category_names = {row['id']: row['name'] for row in categories}
        
        for i in range(count):
            category_id = random.choice(category_ids)
            category_name = category_names[category_id]
            category_key = CATEGORY_MAPPING.get(category_name, 'notebook')
            
            # Get brand and price info for this category
            brands = CHILEAN_TECH_BRANDS.get(category_key, ['Generic'])
            brand = random.choice(brands)
            
            price_range = PRICE_RANGES.get(category_key, (50000, 500000))
            price = random.randint(*price_range)
            cost = int(price * COST_MARGIN)
            
            # Generate SKU
            sku = self._generate_sku(brand, category_name, i)
            
            # Generate product name
            product_name = self._generate_product_name(brand, category_name, category_key)
            
            product = {
                'sku': sku,
                'name': product_name,
                'brand': brand,
                'model': self._generate_model(category_key),
                'category_id': category_id,
                'description': self._generate_description(category_name, product_name),
                'unit': 'UNIT',
                'cost': cost,
                'price': price,
                'tax_rate': DEFAULT_TAX_RATE,
                'track_serial': 0,  # No serial tracking for now
                'status': 'ACTIVE',
                'created_at': datetime.now().isoformat(),
                'updated_at': datetime.now().isoformat()
            }
            products.append(product)
        
        # Insert products
        self.db.execute_batch_insert(
            'product',
            ['sku', 'name', 'brand', 'model', 'category_id', 'description', 'unit',
             'cost', 'price', 'tax_rate', 'track_serial', 'status', 'created_at', 'updated_at'],
            products
        )
        
        # Fetch and map product IDs
        result = self.db.execute_query("SELECT id, sku FROM product", fetch=True)
        for row in result:
            self.product_map[row['sku']] = row['id']
        
        return list(self.product_map.values())

    def generate_product_suppliers(self) -> int:
        """Generate product-supplier relationships.

        Returns:
            Number of relationships created
        """
        relationships = []
        
        # Get all products and suppliers
        products = self.db.execute_query("SELECT id, sku, cost FROM product", fetch=True)
        suppliers = list(self.supplier_map.keys())
        
        if not products or not suppliers:
            return 0
        
        for product in products:
            # Each product has 1-3 suppliers
            num_suppliers = random.randint(1, 3)
            selected_suppliers = random.sample(suppliers, min(num_suppliers, len(suppliers)))
            
            for idx, supplier_name in enumerate(selected_suppliers):
                supplier_id = self.supplier_map[supplier_name]
                base_cost = product['cost']
                
                # Vary cost by supplier (±10%)
                cost_variation = random.uniform(0.9, 1.1)
                purchase_cost = int(base_cost * cost_variation)
                
                # First supplier is primary
                is_primary = 1 if idx == 0 else 0
                
                relationship = {
                    'product_id': product['id'],
                    'supplier_id': supplier_id,
                    'supplier_sku': f"{supplier_name[:3].upper()}-{product['sku']}",
                    'purchase_cost': purchase_cost,
                    'lead_time_days': random.randint(*LEAD_TIME_DAYS_RANGE),
                    'is_primary': is_primary
                }
                relationships.append(relationship)
        
        # Insert relationships
        return self.db.execute_batch_insert(
            'product_supplier',
            ['product_id', 'supplier_id', 'supplier_sku', 'purchase_cost', 'lead_time_days', 'is_primary'],
            relationships
        )

    def _generate_sku(self, brand: str, category: str, index: int) -> str:
        """Generate a unique SKU.

        Args:
            brand: Product brand
            category: Product category
            index: Product index

        Returns:
            SKU string
        """
        brand_code = brand[:3].upper()
        category_code = category[:3].upper()
        number = str(index + 1).zfill(5)
        return f"{brand_code}-{category_code}-{number}"

    def _generate_product_name(self, brand: str, category: str, category_key: str) -> str:
        """Generate a realistic product name.

        Args:
            brand: Product brand
            category: Product category
            category_key: Category key for config lookup

        Returns:
            Product name
        """
        templates = {
            'cpu': [
                f"{brand} Procesador {category} Quad Core",
                f"{brand} {category} Hexa Core", 
                f"{brand} {category} Octa Core",
                f"{brand} Procesador {category} Gaming"
            ],
            'gpu': [
                f"{brand} Tarjeta Gráfica {category} 8GB",
                f"{brand} {category} Gaming 6GB",
                f"{brand} {category} RTX 12GB",
                f"{brand} Gráfica {category} 4GB"
            ],
            'ram': [
                f"{brand} Memoria RAM {category} 8GB",
                f"{brand} {category} 16GB DDR4",
                f"{brand} RAM {category} 32GB",
                f"{brand} Memoria {category} Gaming"
            ],
            'storage': [
                f"{brand} SSD {category} 512GB",
                f"{brand} {category} 1TB NVMe",
                f"{brand} Disco {category} 2TB",
                f"{brand} SSD {category} 256GB"
            ],
            'mouse': [
                f"{brand} Mouse {category} Gaming",
                f"{brand} {category} Inalámbrico",
                f"{brand} Mouse {category} RGB",
                f"{brand} {category} Ergonómico"
            ],
            'keyboard': [
                f"{brand} Teclado {category} Mecánico",
                f"{brand} {category} Gaming RGB",
                f"{brand} Teclado {category} Inalámbrico",
                f"{brand} {category} Multimedia"
            ],
            'notebook': [
                f"{brand} Notebook {category} 15.6\"",
                f"{brand} Laptop {category} 14\"",
                f"{brand} {category} Gaming 17.3\"",
                f"{brand} Notebook {category} Ultrabook"
            ]
        }
        
        templates_list = templates.get(category_key, [f"{brand} {category}"])
        return random.choice(templates_list)

    def _generate_model(self, category_key: str) -> str:
        """Generate a model identifier.

        Args:
            category_key: Category key

        Returns:
            Model string
        """
        year = random.randint(2023, 2025)
        series = random.choice(['Pro', 'Max', 'Ultra', 'Elite', 'Gaming', 'Standard'])
        version = random.randint(100, 999)
        return f"{series}-{version}-{year}"

    def _generate_description(self, category: str, product_name: str) -> str:
        """Generate a product description.

        Args:
            category: Product category
            product_name: Product name

        Returns:
            Description string
        """
        descriptions = [
            f"Alta calidad y rendimiento para {category.lower()}. Ideal para usuarios exigentes.",
            f"Producto {category.lower()} de última generación con tecnología de punta.",
            f"Diseñado para ofrecer máximo rendimiento en aplicaciones de {category.lower()}.",
            f"Equipamiento profesional para {category.lower()} con garantía de calidad."
        ]
        return random.choice(descriptions)

    def generate_catalog(self, supplier_count: int = 15, product_count: int = 200) -> Dict[str, int]:
        """Generate complete catalog.

        Args:
            supplier_count: Number of suppliers to generate
            product_count: Number of products to generate

        Returns:
            Dictionary with generation statistics
        """
        stats = {}
        
        # Generate suppliers
        supplier_ids = self.generate_suppliers(supplier_count)
        stats['suppliers'] = len(supplier_ids)
        
        # Generate products
        product_ids = self.generate_products(product_count)
        stats['products'] = len(product_ids)
        
        # Generate product-supplier relationships
        relationships = self.generate_product_suppliers()
        stats['product_suppliers'] = relationships
        
        return stats

    def get_random_product(self) -> Dict[str, Any]:
        """Get a random product from the database.

        Returns:
            Product data dictionary
        """
        result = self.db.execute_query(
            "SELECT * FROM product WHERE status = 'ACTIVE' ORDER BY RANDOM() LIMIT 1",
            fetch=True
        )
        if result:
            return dict(result[0])
        return {}

    def get_products_by_category(self, category_name: str) -> List[Dict[str, Any]]:
        """Get products by category name.

        Args:
            category_name: Category name

        Returns:
            List of product dictionaries
        """
        result = self.db.execute_query(
            """SELECT p.* FROM product p 
               JOIN category c ON p.category_id = c.id 
               WHERE c.name = ? AND p.status = 'ACTIVE'""",
            (category_name,),
            fetch=True
        )
        return [dict(row) for row in result]

    def get_category_stats(self) -> Dict[str, int]:
        """Get product count by category.

        Returns:
            Dictionary mapping category names to product counts
        """
        result = self.db.execute_query(
            """SELECT c.name, COUNT(p.id) as count 
               FROM category c 
               LEFT JOIN product p ON c.id = p.category_id 
               WHERE c.parent_id IS NOT NULL 
               GROUP BY c.name""",
            fetch=True
        )
        return {row['name']: row['count'] for row in result}
