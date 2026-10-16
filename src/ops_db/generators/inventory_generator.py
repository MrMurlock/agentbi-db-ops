"""Inventory data generator for stock movements and purchase orders."""

import random
from typing import List, Dict, Any, Optional
from datetime import datetime, timedelta

from ops_db.config import (
    INITIAL_STOCK_RANGE, REORDER_POINT, REORDER_QUANTITY,
    LEAD_TIME_DAYS_RANGE, WAREHOUSES
)
from ops_db.utils import generate_order_number, get_next_business_day, is_business_day


class InventoryGenerator:
    """Generates inventory data including stock movements and purchase orders."""

    def __init__(self, db_manager):
        """Initialize inventory generator.

        Args:
            db_manager: Database manager instance
        """
        self.db = db_manager
        self.warehouse_map = {}  # Maps warehouse code to warehouse ID

    def generate_initial_stock(self) -> Dict[str, int]:
        """Generate initial stock for all products in all warehouses.

        Returns:
            Dictionary with generation statistics
        """
        stats = {'stock_records': 0, 'stock_movements': 0}
        
        # Ensure warehouses exist
        self._ensure_warehouses()
        
        # Get all products
        products = self.db.execute_query(
            "SELECT id, cost FROM product WHERE status = 'ACTIVE'",
            fetch=True
        )
        
        if not products:
            return stats
        
        # Get warehouse IDs
        warehouses = self.db.execute_query("SELECT id, code FROM warehouse", fetch=True)
        for row in warehouses:
            self.warehouse_map[row['code']] = row['id']
        
        warehouse_ids = list(self.warehouse_map.values())
        
        # Generate initial stock and movements
        for product in products:
            for warehouse_id in warehouse_ids:
                # Random initial stock
                initial_quantity = random.randint(*INITIAL_STOCK_RANGE)
                
                if initial_quantity > 0:
                    # Create stock record
                    try:
                        self.db.execute_query(
                            """INSERT INTO stock (product_id, warehouse_id, quantity_on_hand, quantity_reserved, updated_at)
                               VALUES (?, ?, ?, 0, ?)""",
                            (product['id'], warehouse_id, initial_quantity, datetime.now().isoformat())
                        )
                        stats['stock_records'] += 1
                        
                        # Create corresponding stock movement
                        movement = {
                            'product_id': product['id'],
                            'warehouse_id': warehouse_id,
                            'movement_type': 'ADJUSTMENT',
                            'quantity': initial_quantity,  # Positive for initial stock
                            'unit_cost': product['cost'],
                            'reference_type': None,  # No reference for initial stock
                            'reference_id': None,
                            'created_at': datetime.now().isoformat()
                        }
                        
                        self.db.execute_query(
                            """INSERT INTO stock_movement (
                                product_id, warehouse_id, movement_type, quantity, unit_cost, reference_type, reference_id, created_at
                            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?)""",
                            (movement['product_id'], movement['warehouse_id'], movement['movement_type'],
                             movement['quantity'], movement['unit_cost'], movement['reference_type'],
                             movement['reference_id'], movement['created_at'])
                        )
                        stats['stock_movements'] += 1
                        
                    except Exception as e:
                        print(f"Error creating initial stock: {e}")
        
        self.db.connect().commit()
        return stats

    def _ensure_warehouses(self) -> None:
        """Ensure warehouse records exist in database."""
        for warehouse_config in WAREHOUSES:
            # Check if warehouse exists
            result = self.db.execute_query(
                "SELECT id FROM warehouse WHERE code = ?",
                (warehouse_config['code'],),
                fetch=True
            )
            
            if not result:
                # Create warehouse
                try:
                    self.db.execute_query(
                        """INSERT INTO warehouse (code, name, type, is_active)
                           VALUES (?, ?, ?, ?)""",
                        (warehouse_config['code'], warehouse_config['name'],
                         warehouse_config['type'], 1)
                    )
                    self.db.connect().commit()
                except Exception as e:
                    print(f"Error creating warehouse: {e}")

    def generate_purchase_orders(
        self,
        start_date: datetime,
        end_date: datetime,
        frequency_days: int = 7
    ) -> Dict[str, int]:
        """Generate purchase orders and goods receipts over time.

        Args:
            start_date: Start date for purchase orders
            end_date: End date for purchase orders
            frequency_days: Days between purchase order cycles

        Returns:
            Dictionary with generation statistics
        """
        stats = {
            'purchase_orders': 0,
            'purchase_order_items': 0,
            'goods_receipts': 0,
            'stock_movements': 0
        }
        
        current_date = start_date
        
        while current_date <= end_date:
            # Check if we should create purchase orders this day
            if is_business_day(current_date):
                day_stats = self._generate_purchase_order_cycle(current_date)
                stats['purchase_orders'] += day_stats['purchase_orders']
                stats['purchase_order_items'] += day_stats['purchase_order_items']
                stats['goods_receipts'] += day_stats['goods_receipts']
                stats['stock_movements'] += day_stats['stock_movements']
            
            current_date += timedelta(days=frequency_days)
        
        return stats

    def _generate_purchase_order_cycle(self, date: datetime) -> Dict[str, int]:
        """Generate a single purchase order cycle.

        Args:
            date: Date for purchase order

        Returns:
            Dictionary with cycle statistics
        """
        stats = {
            'purchase_orders': 0,
            'purchase_order_items': 0,
            'goods_receipts': 0,
            'stock_movements': 0
        }
        
        # Get suppliers
        suppliers = self.db.execute_query("SELECT id, name FROM supplier", fetch=True)
        if not suppliers:
            return stats
        
        # Generate 1-3 purchase orders per cycle
        num_orders = random.randint(1, 3)
        selected_suppliers = random.sample(suppliers, min(num_orders, len(suppliers)))
        
        for supplier in selected_suppliers:
            # Get products from this supplier
            products = self.db.execute_query(
                """SELECT p.id, p.cost, ps.purchase_cost, ps.lead_time_days
                   FROM product p
                   JOIN product_supplier ps ON p.id = ps.product_id
                   WHERE ps.supplier_id = ? AND p.status = 'ACTIVE'
                   LIMIT 10""",
                (supplier['id'],),
                fetch=True
            )
            
            if not products:
                continue
            
            # Create purchase order
            order_number = generate_order_number('PO')
            lead_time = random.randint(*LEAD_TIME_DAYS_RANGE)
            expected_at = get_next_business_day(date, lead_time)
            
            try:
                self.db.execute_query(
                    """INSERT INTO purchase_order (
                        order_number, supplier_id, status, currency,
                        subtotal, tax_amount, total_amount, ordered_at, expected_at, created_at
                    ) VALUES (?, ?, 'SENT', 'CLP', 0, 0, 0, ?, ?, ?)""",
                    (order_number, supplier['id'], date.isoformat(), expected_at.isoformat(), date.isoformat())
                )
                
                purchase_order_id = self.db.get_last_insert_id()
                stats['purchase_orders'] += 1
                
                # Add items to purchase order
                num_items = random.randint(3, 8)
                selected_products = random.sample(products, min(num_items, len(products)))
                
                subtotal = 0
                for product in selected_products:
                    quantity = random.randint(*REORDER_QUANTITY)
                    unit_cost = product['purchase_cost']
                    item_subtotal = quantity * unit_cost
                    subtotal += item_subtotal
                    
                    self.db.execute_query(
                        """INSERT INTO purchase_order_item (
                            purchase_order_id, product_id, quantity, unit_cost, subtotal
                        ) VALUES (?, ?, ?, ?, ?)""",
                        (purchase_order_id, product['id'], quantity, unit_cost, item_subtotal)
                    )
                    stats['purchase_order_items'] += 1
                
                # Update purchase order totals
                tax_amount = subtotal * 0.19  # 19% IVA
                total_amount = subtotal + tax_amount
                
                self.db.execute_query(
                    """UPDATE purchase_order 
                       SET subtotal = ?, tax_amount = ?, total_amount = ?, status = 'CONFIRMED'
                       WHERE id = ?""",
                    (subtotal, tax_amount, total_amount, purchase_order_id)
                )
                
                # Generate goods receipt (typically after lead time)
                received_at = get_next_business_day(expected_at, random.randint(1, 3))
                
                # Select random warehouse
                warehouse_id = random.choice(list(self.warehouse_map.values()))
                
                self.db.execute_query(
                    """INSERT INTO goods_receipt (purchase_order_id, warehouse_id, status, received_at)
                       VALUES (?, ?, 'RECEIVED', ?)""",
                    (purchase_order_id, warehouse_id, received_at.isoformat())
                )
                
                goods_receipt_id = self.db.get_last_insert_id()
                stats['goods_receipts'] += 1
                
                # Update purchase order status
                self.db.execute_query(
                    "UPDATE purchase_order SET status = 'RECEIVED', received_at = ? WHERE id = ?",
                    (received_at.isoformat(), purchase_order_id)
                )
                
                # Create stock movements for received items
                for product in selected_products:
                    # Get the quantity from purchase order item
                    item_result = self.db.execute_query(
                        """SELECT quantity, unit_cost FROM purchase_order_item 
                           WHERE purchase_order_id = ? AND product_id = ?""",
                        (purchase_order_id, product['id']),
                        fetch=True
                    )
                    
                    if item_result:
                        quantity = item_result[0]['quantity']
                        unit_cost = item_result[0]['unit_cost']
                        
                        # Create positive stock movement
                        self.db.execute_query(
                            """INSERT INTO stock_movement (
                                product_id, warehouse_id, movement_type, quantity, unit_cost,
                                reference_type, reference_id, created_at
                            ) VALUES (?, ?, 'PURCHASE', ?, ?, 'GOODS_RECEIPT', ?, ?)""",
                            (product['id'], warehouse_id, quantity, unit_cost, goods_receipt_id, received_at.isoformat())
                        )
                        stats['stock_movements'] += 1
                        
                        # Update stock table
                        self.db.apply_stock_movement(product['id'], warehouse_id, quantity)
                
                self.db.connect().commit()
                
            except Exception as e:
                print(f"Error generating purchase order cycle: {e}")
        
        return stats

    def generate_sales_stock_movements(self) -> Dict[str, int]:
        """Generate stock movements for sales (negative quantities).

        Returns:
            Dictionary with generation statistics
        """
        stats = {'movements': 0}
        
        # Get completed sales orders
        orders = self.db.execute_query(
            """SELECT id, created_at FROM sales_order 
               WHERE status IN ('PAID', 'PROCESSING', 'SHIPPED', 'DELIVERED', 'COMPLETED')
               ORDER BY created_at""",
            fetch=True
        )
        
        if not orders:
            return stats
        
        # Get primary warehouse
        warehouse_id = self.warehouse_map.get('CENTRAL')
        if not warehouse_id:
            warehouse_result = self.db.execute_query(
                "SELECT id FROM warehouse WHERE code = 'CENTRAL'",
                fetch=True
            )
            if warehouse_result:
                warehouse_id = warehouse_result[0]['id']
            else:
                return stats
        
        for order in orders:
            # Get order items
            items = self.db.execute_query(
                """SELECT product_id, quantity, unit_cost FROM sales_order_item 
                   WHERE sales_order_id = ?""",
                (order['id'],),
                fetch=True
            )
            
            for item in items:
                # Create negative stock movement for sale
                try:
                    self.db.execute_query(
                        """INSERT INTO stock_movement (
                            product_id, warehouse_id, movement_type, quantity, unit_cost,
                            reference_type, reference_id, created_at
                        ) VALUES (?, ?, 'SALE', ?, ?, 'SALES_ORDER', ?, ?)""",
                        (item['product_id'], warehouse_id, -item['quantity'], 
                         item['unit_cost'], order['id'], order['created_at'])
                    )
                    stats['movements'] += 1
                    
                    # Update stock table
                    self.db.apply_stock_movement(item['product_id'], warehouse_id, -item['quantity'])
                    
                except Exception as e:
                    print(f"Error creating sales stock movement: {e}")
        
        self.db.connect().commit()
        return stats

    def generate_stock_transfers(self) -> Dict[str, int]:
        """Generate stock transfers between warehouses.

        Returns:
            Dictionary with generation statistics
        """
        stats = {'transfers': 0}
        
        if len(self.warehouse_map) < 2:
            return stats
        
        warehouse_ids = list(self.warehouse_map.values())
        
        # Get some products with stock
        products = self.db.execute_query(
            """SELECT DISTINCT p.id, p.cost 
               FROM product p
               JOIN stock s ON p.id = s.product_id
               WHERE s.quantity_on_hand > 20
               LIMIT 50""",
            fetch=True
        )
        
        for product in products:
            # Random source and destination warehouses
            source_warehouse = random.choice(warehouse_ids)
            dest_warehouse = random.choice([w for w in warehouse_ids if w != source_warehouse])
            
            # Transfer quantity
            transfer_quantity = random.randint(5, 15)
            
            # Create transfer out movement
            try:
                self.db.execute_query(
                    """INSERT INTO stock_movement (
                        product_id, warehouse_id, movement_type, quantity, unit_cost,
                        reference_type, reference_id, created_at
                    ) VALUES (?, ?, 'TRANSFER_OUT', ?, ?, NULL, NULL, ?)""",
                    (product['id'], source_warehouse, -transfer_quantity, 
                     product['cost'], datetime.now().isoformat())
                )
                
                # Create transfer in movement
                self.db.execute_query(
                    """INSERT INTO stock_movement (
                        product_id, warehouse_id, movement_type, quantity, unit_cost,
                        reference_type, reference_id, created_at
                    ) VALUES (?, ?, 'TRANSFER_IN', ?, ?, NULL, NULL, ?)""",
                    (product['id'], dest_warehouse, transfer_quantity, 
                     product['cost'], datetime.now().isoformat())
                )
                
                # Update stock tables
                self.db.apply_stock_movement(product['id'], source_warehouse, -transfer_quantity)
                self.db.apply_stock_movement(product['id'], dest_warehouse, transfer_quantity)
                
                stats['transfers'] += 2
                
            except Exception as e:
                print(f"Error creating stock transfer: {e}")
        
        self.db.connect().commit()
        return stats

    def get_inventory_statistics(self) -> Dict[str, Any]:
        """Get inventory statistics.

        Returns:
            Dictionary with inventory statistics
        """
        total_stock = self.db.get_table_count('stock')
        total_movements = self.db.get_table_count('stock_movement')
        total_purchase_orders = self.db.get_table_count('purchase_order')
        total_goods_receipts = self.db.get_table_count('goods_receipt')
        
        # Get stock by warehouse
        warehouse_result = self.db.execute_query(
            """SELECT w.code, SUM(s.quantity_on_hand) as total_stock
               FROM warehouse w
               LEFT JOIN stock s ON w.id = s.warehouse_id
               GROUP BY w.code""",
            fetch=True
        )
        warehouse_stock = {row['code']: row['total_stock'] for row in warehouse_result}
        
        # Get movement type distribution
        movement_result = self.db.execute_query(
            "SELECT movement_type, COUNT(*) as count FROM stock_movement GROUP BY movement_type",
            fetch=True
        )
        movement_dist = {row['movement_type']: row['count'] for row in movement_result}
        
        return {
            'total_stock_records': total_stock,
            'total_stock_movements': total_movements,
            'total_purchase_orders': total_purchase_orders,
            'total_goods_receipts': total_goods_receipts,
            'warehouse_stock': warehouse_stock,
            'movement_distribution': movement_dist
        }
