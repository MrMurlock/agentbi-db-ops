"""Tests for data generators."""

import pytest
import tempfile
import os
from pathlib import Path
from datetime import datetime

from ops_db.database import DatabaseManager
from ops_db.generators import (
    CatalogGenerator,
    CustomerGenerator,
    OrderGenerator,
    InventoryGenerator,
    FulfillmentGenerator
)


class TestCatalogGenerator:
    """Test catalog data generation."""

    @pytest.fixture
    def db_manager(self):
        """Create a temporary database with schema."""
        fd, db_path = tempfile.mkstemp(suffix='.sqlite')
        os.close(fd)
        
        script_dir = Path(__file__).parent.parent / 'src' / 'ops_db'
        schema_path = str(script_dir / 'schema.sql')
        
        db = DatabaseManager(db_path)
        db.create_schema(schema_path)
        
        yield db
        
        db.close()
        if os.path.exists(db_path):
            os.unlink(db_path)

    def test_generate_suppliers(self, db_manager):
        """Test supplier generation."""
        generator = CatalogGenerator(db_manager)
        supplier_ids = generator.generate_suppliers(count=5)
        
        assert len(supplier_ids) == 5
        assert db_manager.get_table_count('supplier') == 5

    def test_generate_products(self, db_manager):
        """Test product generation."""
        generator = CatalogGenerator(db_manager)
        supplier_ids = generator.generate_suppliers(count=3)
        product_ids = generator.generate_products(count=10)
        
        assert len(product_ids) == 10
        assert db_manager.get_table_count('product') == 10

    def test_generate_product_suppliers(self, db_manager):
        """Test product-supplier relationship generation."""
        generator = CatalogGenerator(db_manager)
        generator.generate_suppliers(count=3)
        generator.generate_products(count=5)
        relationships = generator.generate_product_suppliers()
        
        assert relationships > 0
        assert db_manager.get_table_count('product_supplier') == relationships

    def test_generate_catalog(self, db_manager):
        """Test complete catalog generation."""
        generator = CatalogGenerator(db_manager)
        stats = generator.generate_catalog(supplier_count=5, product_count=20)
        
        assert stats['suppliers'] == 5
        assert stats['products'] == 20
        assert stats['product_suppliers'] > 0


class TestCustomerGenerator:
    """Test customer data generation."""

    @pytest.fixture
    def db_manager(self):
        """Create a temporary database with schema."""
        fd, db_path = tempfile.mkstemp(suffix='.sqlite')
        os.close(fd)
        
        script_dir = Path(__file__).parent.parent / 'src' / 'ops_db'
        schema_path = str(script_dir / 'schema.sql')
        
        db = DatabaseManager(db_path)
        db.create_schema(schema_path)
        
        yield db
        
        db.close()
        if os.path.exists(db_path):
            os.unlink(db_path)

    def test_generate_customers(self, db_manager):
        """Test customer generation."""
        generator = CustomerGenerator(db_manager)
        customer_ids = generator.generate_customers(count=10)
        
        assert len(customer_ids) == 10
        assert db_manager.get_table_count('customer') == 10

    def test_get_random_customer(self, db_manager):
        """Test getting random customer."""
        generator = CustomerGenerator(db_manager)
        generator.generate_customers(count=5)
        
        customer = generator.get_random_customer()
        assert customer is not None
        assert 'id' in customer
        assert 'first_name' in customer
        assert 'last_name' in customer

    def test_customer_chilean_context(self, db_manager):
        """Test that customers have Chilean context."""
        generator = CustomerGenerator(db_manager)
        generator.generate_customers(count=1)
        
        customer = generator.get_random_customer()
        assert customer['country'] == 'Chile'
        assert customer['region'] is not None
        assert customer['commune'] is not None


class TestInventoryGenerator:
    """Test inventory data generation."""

    @pytest.fixture
    def db_manager(self):
        """Create a temporary database with schema and catalog."""
        fd, db_path = tempfile.mkstemp(suffix='.sqlite')
        os.close(fd)
        
        script_dir = Path(__file__).parent.parent / 'src' / 'ops_db'
        schema_path = str(script_dir / 'schema.sql')
        
        db = DatabaseManager(db_path)
        db.create_schema(schema_path)
        
        # Generate catalog first
        catalog_gen = CatalogGenerator(db)
        catalog_gen.generate_catalog(supplier_count=3, product_count=10)
        
        yield db
        
        db.close()
        if os.path.exists(db_path):
            os.unlink(db_path)

    def test_generate_initial_stock(self, db_manager):
        """Test initial stock generation."""
        generator = InventoryGenerator(db_manager)
        stats = generator.generate_initial_stock()
        
        assert stats['stock_records'] > 0
        assert stats['stock_movements'] > 0
        assert db_manager.get_table_count('stock') > 0
        assert db_manager.get_table_count('stock_movement') > 0

    def test_ensure_warehouses(self, db_manager):
        """Test warehouse creation."""
        generator = InventoryGenerator(db_manager)
        generator._ensure_warehouses()
        
        assert db_manager.get_table_count('warehouse') > 0


class TestOrderGenerator:
    """Test order data generation."""

    @pytest.fixture
    def db_manager(self):
        """Create a temporary database with schema, catalog, and customers."""
        fd, db_path = tempfile.mkstemp(suffix='.sqlite')
        os.close(fd)
        
        script_dir = Path(__file__).parent.parent / 'src' / 'ops_db'
        schema_path = str(script_dir / 'schema.sql')
        
        db = DatabaseManager(db_path)
        db.create_schema(schema_path)
        
        # Generate catalog and customers
        catalog_gen = CatalogGenerator(db)
        catalog_gen.generate_catalog(supplier_count=3, product_count=10)
        
        customer_gen = CustomerGenerator(db)
        customer_gen.generate_customers(count=5)
        
        # Generate initial stock
        inventory_gen = InventoryGenerator(db)
        inventory_gen.generate_initial_stock()
        
        yield db
        
        db.close()
        if os.path.exists(db_path):
            os.unlink(db_path)

    def test_generate_single_order(self, db_manager):
        """Test single order generation."""
        generator = OrderGenerator(db_manager)
        order_id = generator._generate_single_order(datetime.now())
        
        assert order_id is not None
        assert db_manager.get_table_count('sales_order') == 1

    def test_generate_orders_for_day(self, db_manager):
        """Test order generation for a single day."""
        generator = OrderGenerator(db_manager)
        date = datetime.now()
        stats = generator._generate_orders_for_day(date, target_count=3)
        
        assert stats['orders'] == 3
        assert db_manager.get_table_count('sales_order') == 3

    def test_generate_orders_for_period(self, db_manager):
        """Test order generation for a time period."""
        generator = OrderGenerator(db_manager)
        start_date = datetime(2025, 1, 1)
        end_date = datetime(2025, 1, 7)  # 1 week
        
        stats = generator.generate_orders_for_period(
            start_date=start_date,
            end_date=end_date,
            target_orders=10,
            inject_anomalies=False
        )
        
        assert stats['total_orders'] > 0
        assert stats['days_processed'] == 7


class TestFulfillmentGenerator:
    """Test fulfillment data generation."""

    @pytest.fixture
    def db_manager(self):
        """Create a temporary database with complete data."""
        fd, db_path = tempfile.mkstemp(suffix='.sqlite')
        os.close(fd)
        
        script_dir = Path(__file__).parent.parent / 'src' / 'ops_db'
        schema_path = str(script_dir / 'schema.sql')
        
        db = DatabaseManager(db_path)
        db.create_schema(schema_path)
        
        # Generate complete dataset
        catalog_gen = CatalogGenerator(db)
        catalog_gen.generate_catalog(supplier_count=3, product_count=10)
        
        customer_gen = CustomerGenerator(db)
        customer_gen.generate_customers(count=5)
        
        inventory_gen = InventoryGenerator(db)
        inventory_gen.generate_initial_stock()
        
        # Generate some paid orders
        order_gen = OrderGenerator(db)
        order_gen.generate_orders_for_period(
            start_date=datetime(2025, 1, 1),
            end_date=datetime(2025, 1, 3),
            target_orders=5,
            inject_anomalies=False
        )
        
        yield db
        
        db.close()
        if os.path.exists(db_path):
            os.unlink(db_path)

    def test_generate_shipments(self, db_manager):
        """Test shipment generation."""
        generator = FulfillmentGenerator(db_manager)
        stats = generator.generate_shipments(
            start_date=datetime(2025, 1, 1),
            end_date=datetime(2025, 1, 10)
        )
        
        assert stats['shipments'] > 0
        assert db_manager.get_table_count('shipment') > 0

    def test_select_carrier(self, db_manager):
        """Test carrier selection."""
        generator = FulfillmentGenerator(db_manager)
        
        carrier = generator._select_carrier('Santiago')
        assert carrier is not None
        assert isinstance(carrier, str)

    def test_get_fulfillment_statistics(self, db_manager):
        """Test fulfillment statistics generation."""
        generator = FulfillmentGenerator(db_manager)
        generator.generate_shipments(
            start_date=datetime(2025, 1, 1),
            end_date=datetime(2025, 1, 10)
        )
        
        stats = generator.get_fulfillment_statistics()
        assert 'total_shipments' in stats
        assert 'status_distribution' in stats
        assert 'carrier_distribution' in stats
