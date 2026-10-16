"""Tests for database schema creation and validation."""

import pytest
import sqlite3
from pathlib import Path
import tempfile
import os

from ops_db.database import DatabaseManager


class TestDatabaseSchema:
    """Test database schema creation and validation."""

    @pytest.fixture
    def db_manager(self):
        """Create a temporary database manager for testing."""
        # Create temporary database file
        fd, db_path = tempfile.mkstemp(suffix='.sqlite')
        os.close(fd)
        
        # Get schema path
        script_dir = Path(__file__).parent.parent / 'src' / 'ops_db'
        schema_path = str(script_dir / 'schema.sql')
        
        db = DatabaseManager(db_path)
        db.create_schema(schema_path)
        
        yield db
        
        # Cleanup
        db.close()
        if os.path.exists(db_path):
            os.unlink(db_path)

    def test_schema_creation(self, db_manager):
        """Test that schema is created successfully."""
        # Check that main tables exist
        tables = [
            'category', 'supplier', 'product', 'product_supplier',
            'customer', 'sales_order', 'sales_order_item', 'payment',
            'shipment', 'purchase_order', 'purchase_order_item',
            'warehouse', 'goods_receipt', 'stock', 'stock_movement',
            'return_order', 'return_item'
        ]
        
        for table in tables:
            assert db_manager.table_exists(table), f"Table {table} should exist"

    def test_foreign_key_constraints(self, db_manager):
        """Test foreign key constraints are enforced."""
        # Try to insert a sales order item with invalid product_id
        with pytest.raises(sqlite3.IntegrityError):
            db_manager.execute_query(
                """INSERT INTO sales_order_item 
                   (sales_order_id, product_id, quantity, unit_price, discount_amount, tax_amount, subtotal, total, unit_cost)
                   VALUES (99999, 99999, 1, 100.0, 0, 19.0, 100.0, 119.0, 80.0)"""
            )

    def test_check_constraints(self, db_manager):
        """Test CHECK constraints are enforced."""
        # Try to insert a product with negative price
        with pytest.raises(sqlite3.IntegrityError):
            db_manager.execute_query(
                """INSERT INTO product (sku, name, brand, category_id, cost, price, tax_rate, status)
                   VALUES ('TEST-001', 'Test Product', 'Test Brand', 1, 50.0, -100.0, 0.19, 'ACTIVE')"""
            )

    def test_unique_constraints(self, db_manager):
        """Test UNIQUE constraints are enforced."""
        # Note: SQLite treats NULL values as unique in constraints, so we test with non-NULL parent_id
        
        # Insert a category with parent_id
        db_manager.execute_query(
            "INSERT INTO category (parent_id, name) VALUES (1, 'Test Category')"
        )
        
        # Try to insert duplicate category (same parent_id and name)
        with pytest.raises(sqlite3.IntegrityError):
            db_manager.execute_query(
                "INSERT INTO category (parent_id, name) VALUES (1, 'Test Category')"
            )
        
        # But we can insert the same name with different parent_id
        db_manager.execute_query(
            "INSERT INTO category (parent_id, name) VALUES (2, 'Test Category')"
        )
        
        # Test product SKU uniqueness
        db_manager.execute_query(
            """INSERT INTO product (sku, name, brand, category_id, cost, price, tax_rate, status)
               VALUES ('TEST-001', 'Test Product', 'Test Brand', 1, 50.0, 100.0, 0.19, 'ACTIVE')"""
        )
        
        # Try to insert duplicate SKU
        with pytest.raises(sqlite3.IntegrityError):
            db_manager.execute_query(
                """INSERT INTO product (sku, name, brand, category_id, cost, price, tax_rate, status)
                   VALUES ('TEST-001', 'Another Product', 'Test Brand', 1, 50.0, 100.0, 0.19, 'ACTIVE')"""
            )

    def test_seed_data(self, db_manager):
        """Test that seed data is inserted correctly."""
        # Check that seed categories exist
        result = db_manager.execute_query(
            "SELECT COUNT(*) as count FROM category",
            fetch=True
        )
        assert result[0]['count'] > 0, "Seed categories should exist"
        
        # Check that seed warehouses exist
        result = db_manager.execute_query(
            "SELECT COUNT(*) as count FROM warehouse",
            fetch=True
        )
        assert result[0]['count'] > 0, "Seed warehouses should exist"

    def test_indexes(self, db_manager):
        """Test that indexes are created."""
        # Get index information
        result = db_manager.execute_query(
            "SELECT name FROM sqlite_master WHERE type = 'index' AND name NOT LIKE 'sqlite_%'",
            fetch=True
        )
        
        # Check that some indexes exist
        index_names = [row['name'] for row in result]
        assert len(index_names) > 0, "Indexes should be created"
        
        # Check for specific important indexes
        assert 'idx_sales_order_created_at' in index_names, "Order date index should exist"
        assert 'idx_stock_movement_created_at' in index_names, "Stock movement date index should exist"

    def test_enum_constraints(self, db_manager):
        """Test that ENUM-like constraints work (using CHECK constraints)."""
        # Try to insert a product with invalid status
        with pytest.raises(sqlite3.IntegrityError):
            db_manager.execute_query(
                """INSERT INTO product (sku, name, brand, category_id, cost, price, tax_rate, status)
                   VALUES ('TEST-002', 'Test Product', 'Test Brand', 1, 50.0, 100.0, 0.19, 'INVALID_STATUS')"""
            )

    def test_stock_movement_quantity_constraint(self, db_manager):
        """Test that stock movement quantity cannot be zero."""
        # Get a valid product and warehouse
        product_result = db_manager.execute_query(
            "SELECT id FROM product LIMIT 1",
            fetch=True
        )
        warehouse_result = db_manager.execute_query(
            "SELECT id FROM warehouse LIMIT 1",
            fetch=True
        )
        
        if product_result and warehouse_result:
            # Try to insert stock movement with zero quantity
            with pytest.raises(sqlite3.IntegrityError):
                db_manager.execute_query(
                    """INSERT INTO stock_movement 
                       (product_id, warehouse_id, movement_type, quantity, unit_cost, created_at)
                       VALUES (?, ?, 'ADJUSTMENT', 0, 50.0, datetime('now'))""",
                    (product_result[0]['id'], warehouse_result[0]['id'])
                )

    def test_database_connection_management(self, db_manager):
        """Test database connection management."""
        # Test connection is established
        assert db_manager.connection is not None
        
        # Test close and reconnect
        db_manager.close()
        assert db_manager.connection is None
        
        db_manager.connect()
        assert db_manager.connection is not None

    def test_transaction_rollback(self, db_manager):
        """Test transaction rollback on error."""
        initial_count = db_manager.get_table_count('category')
        
        try:
            with db_manager.transaction():
                # Insert some categories
                db_manager.execute_query("INSERT INTO category (name) VALUES ('Test 1')")
                db_manager.execute_query("INSERT INTO category (name) VALUES ('Test 2')")
                # Force an error
                db_manager.execute_query("INSERT INTO category (name) VALUES (NULL)")
        except sqlite3.IntegrityError:
            pass
        
        # Count should be unchanged due to rollback
        final_count = db_manager.get_table_count('category')
        assert initial_count == final_count, "Transaction should have rolled back"
