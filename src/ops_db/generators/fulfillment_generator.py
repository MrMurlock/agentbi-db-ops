"""Fulfillment data generator for shipments and delivery tracking."""

import random
from typing import List, Dict, Any, Optional
from datetime import datetime, timedelta

from ops_db.config import DELIVERY_TIME_DAYS, SHIPPING_COST_RANGE
from ops_db.data import CHILEAN_CARRIERS
from ops_db.utils import generate_tracking_number, generate_delivery_time


class FulfillmentGenerator:
    """Generates fulfillment data including shipments and delivery tracking."""

    def __init__(self, db_manager):
        """Initialize fulfillment generator.

        Args:
            db_manager: Database manager instance
        """
        self.db = db_manager

    def generate_shipments(
        self,
        start_date: datetime,
        end_date: datetime
    ) -> Dict[str, int]:
        """Generate shipments for paid orders.

        Args:
            start_date: Start date for shipments
            end_date: End date for shipments

        Returns:
            Dictionary with generation statistics
        """
        stats = {
            'shipments': 0,
            'delivered': 0,
            'in_transit': 0,
            'pending': 0
        }
        
        # Get paid orders that don't have shipments yet
        orders = self.db.execute_query(
            """SELECT id, total_amount, shipping_region, created_at, paid_at 
               FROM sales_order 
               WHERE status IN ('PAID', 'PROCESSING') 
               AND id NOT IN (SELECT sales_order_id FROM shipment)
               ORDER BY paid_at""",
            fetch=True
        )
        
        if not orders:
            return stats
        
        for order in orders:
            # Determine carrier based on region or random
            carrier = self._select_carrier(order['shipping_region'])
            
            # Generate tracking number
            tracking_number = generate_tracking_number(carrier)
            
            # Calculate shipping cost
            shipping_cost = random.randint(*SHIPPING_COST_RANGE)
            
            # Process order
            try:
                # Create shipment
                shipped_at = self._calculate_ship_date(order['paid_at'], start_date, end_date)
                if shipped_at is None:
                    continue
                
                # Calculate delivery time based on region
                region = order['shipping_region'] or 'Santiago'
                delivery_days = generate_delivery_time(region)
                delivered_at = shipped_at + timedelta(days=delivery_days)
                
                # Determine shipment status based on current date
                current_date = datetime.now()
                if delivered_at <= current_date:
                    status = 'DELIVERED'
                    stats['delivered'] += 1
                elif shipped_at <= current_date:
                    status = 'SHIPPED'
                    stats['in_transit'] += 1
                else:
                    status = 'PENDING'
                    stats['pending'] += 1
                
                self.db.execute_query(
                    """INSERT INTO shipment (
                        sales_order_id, status, carrier, tracking_number, 
                        shipping_cost, shipped_at, delivered_at
                    ) VALUES (?, ?, ?, ?, ?, ?, ?)""",
                    (order['id'], status, carrier, tracking_number, 
                     shipping_cost, shipped_at.isoformat(), 
                     delivered_at.isoformat() if status == 'DELIVERED' else None)
                )
                
                # Update order status
                new_order_status = self._get_order_status_from_shipment(status)
                self.db.execute_query(
                    "UPDATE sales_order SET status = ? WHERE id = ?",
                    (new_order_status, order['id'])
                )
                
                stats['shipments'] += 1
                
            except Exception as e:
                print(f"Error generating shipment: {e}")
        
        self.db.connect().commit()
        return stats

    def _select_carrier(self, region: str = None) -> str:
        """Select a carrier based on region or random.

        Args:
            region: Shipping region

        Returns:
            Carrier name
        """
        if region:
            # Prefer certain carriers for certain regions (simplified logic)
            if 'Santiago' in region or 'Metropolitana' in region:
                preferred = ['Chilexpress', 'Starken', 'Bluexpress']
            elif 'Valparaíso' in region:
                preferred = ['Starken', 'Chilexpress']
            else:
                preferred = ['Correos de Chile', 'Chilexpress']
            
            # 70% chance to use preferred carrier
            if random.random() < 0.7:
                return random.choice(preferred)
        
        return random.choice(CHILEAN_CARRIERS)

    def _calculate_ship_date(
        self,
        paid_at: str,
        start_date: datetime,
        end_date: datetime
    ) -> Optional[datetime]:
        """Calculate shipping date based on payment date.

        Args:
            paid_at: Payment date (ISO string)
            start_date: Simulation start date
            end_date: Simulation end date

        Returns:
            Shipping date or None if outside simulation period
        """
        paid_date = datetime.fromisoformat(paid_at)
        
        # Orders are typically shipped 1-2 business days after payment
        processing_days = random.randint(1, 3)
        ship_date = paid_date + timedelta(days=processing_days)
        
        # Only ship within simulation period
        if start_date <= ship_date <= end_date:
            return ship_date
        
        return None

    def _get_order_status_from_shipment(self, shipment_status: str) -> str:
        """Map shipment status to order status.

        Args:
            shipment_status: Shipment status

        Returns:
            Order status
        """
        status_mapping = {
            'PENDING': 'PROCESSING',
            'PREPARING': 'PROCESSING',
            'SHIPPED': 'SHIPPED',
            'DELIVERED': 'DELIVERED',
            'CANCELLED': 'CANCELLED'
        }
        return status_mapping.get(shipment_status, 'PROCESSING')

    def update_shipment_status(self, current_date: datetime = None) -> Dict[str, int]:
        """Update shipment statuses based on current date.

        Args:
            current_date: Current date (defaults to now)

        Returns:
            Dictionary with update statistics
        """
        if current_date is None:
            current_date = datetime.now()
        
        stats = {
            'updated_to_shipped': 0,
            'updated_to_delivered': 0
        }
        
        # Get pending shipments that should be shipped
        pending_shipments = self.db.execute_query(
            """SELECT id, shipped_at FROM shipment 
               WHERE status = 'PENDING' AND shipped_at <= ?""",
            (current_date.isoformat(),),
            fetch=True
        )
        
        for shipment in pending_shipments:
            try:
                self.db.execute_query(
                    "UPDATE shipment SET status = 'SHIPPED' WHERE id = ?",
                    (shipment['id'],)
                )
                
                # Update corresponding order
                self.db.execute_query(
                    """UPDATE sales_order 
                       SET status = 'SHIPPED' 
                       WHERE id = (SELECT sales_order_id FROM shipment WHERE id = ?)""",
                    (shipment['id'],)
                )
                
                stats['updated_to_shipped'] += 1
                
            except Exception as e:
                print(f"Error updating shipment to shipped: {e}")
        
        # Get shipped shipments that should be delivered
        shipped_shipments = self.db.execute_query(
            """SELECT id, delivered_at FROM shipment 
               WHERE status = 'SHIPPED' AND delivered_at <= ?""",
            (current_date.isoformat(),),
            fetch=True
        )
        
        for shipment in shipped_shipments:
            try:
                self.db.execute_query(
                    "UPDATE shipment SET status = 'DELIVERED' WHERE id = ?",
                    (shipment['id'],)
                )
                
                # Update corresponding order
                self.db.execute_query(
                    """UPDATE sales_order 
                       SET status = 'DELIVERED' 
                       WHERE id = (SELECT sales_order_id FROM shipment WHERE id = ?)""",
                    (shipment['id'],)
                )
                
                stats['updated_to_delivered'] += 1
                
            except Exception as e:
                print(f"Error updating shipment to delivered: {e}")
        
        self.db.connect().commit()
        return stats

    def generate_carrier_performance(self) -> Dict[str, Any]:
        """Generate carrier performance metrics.

        Returns:
            Dictionary with carrier performance data
        """
        # Get shipment counts by carrier
        carrier_result = self.db.execute_query(
            """SELECT carrier, 
                      COUNT(*) as total_shipments,
                      SUM(CASE WHEN status = 'DELIVERED' THEN 1 ELSE 0 END) as delivered,
                      AVG(CASE 
                          WHEN delivered_at IS NOT NULL AND shipped_at IS NOT NULL 
                          THEN julianday(delivered_at) - julianday(shipped_at) 
                          ELSE NULL 
                      END) as avg_delivery_days
               FROM shipment 
               GROUP BY carrier""",
            fetch=True
        )
        
        carrier_performance = []
        for row in carrier_result:
            total = row['total_shipments']
            delivered = row['delivered'] or 0
            avg_days = row['avg_delivery_days'] or 0
            
            carrier_performance.append({
                'carrier': row['carrier'],
                'total_shipments': total,
                'delivered_shipments': delivered,
                'delivery_rate': (delivered / total * 100) if total > 0 else 0,
                'avg_delivery_days': round(avg_days, 1)
            })
        
        return {
            'carrier_performance': carrier_performance,
            'total_carriers': len(carrier_performance)
        }

    def get_fulfillment_statistics(self) -> Dict[str, Any]:
        """Get fulfillment statistics.

        Returns:
            Dictionary with fulfillment statistics
        """
        total_shipments = self.db.get_table_count('shipment')
        
        # Get shipment status distribution
        status_result = self.db.execute_query(
            "SELECT status, COUNT(*) as count FROM shipment GROUP BY status",
            fetch=True
        )
        status_dist = {row['status']: row['count'] for row in status_result}
        
        # Get carrier distribution
        carrier_result = self.db.execute_query(
            "SELECT carrier, COUNT(*) as count FROM shipment GROUP BY carrier",
            fetch=True
        )
        carrier_dist = {row['carrier']: row['count'] for row in carrier_result}
        
        # Calculate average delivery time
        delivery_time_result = self.db.execute_query(
            """SELECT AVG(julianday(delivered_at) - julianday(shipped_at)) as avg_days
               FROM shipment 
               WHERE delivered_at IS NOT NULL AND shipped_at IS NOT NULL""",
            fetch=True
        )
        avg_delivery_time = delivery_time_result[0]['avg_days'] if delivery_time_result else 0
        
        return {
            'total_shipments': total_shipments,
            'status_distribution': status_dist,
            'carrier_distribution': carrier_dist,
            'average_delivery_days': round(avg_delivery_time, 1) if avg_delivery_time else 0
        }

    def process_outstanding_orders(self, current_date: datetime = None) -> Dict[str, int]:
        """Process orders that are ready for shipment.

        Args:
            current_date: Current date (defaults to now)

        Returns:
            Dictionary with processing statistics
        """
        if current_date is None:
            current_date = datetime.now()
        
        stats = {
            'processed': 0,
            'skipped': 0
        }
        
        # Get paid orders that haven't been shipped yet
        orders = self.db.execute_query(
            """SELECT id, paid_at, shipping_region 
               FROM sales_order 
               WHERE status = 'PAID' 
               AND id NOT IN (SELECT sales_order_id FROM shipment)
               AND paid_at <= ?""",
            (current_date.isoformat(),),
            fetch=True
        )
        
        for order in orders:
            # Check if enough time has passed since payment
            paid_date = datetime.fromisoformat(order['paid_at'])
            days_since_payment = (current_date - paid_date).days
            
            # Ship if 1-2 days have passed
            if days_since_payment >= 1:
                try:
                    carrier = self._select_carrier(order['shipping_region'])
                    tracking_number = generate_tracking_number(carrier)
                    shipping_cost = random.randint(*SHIPPING_COST_RANGE)
                    
                    # Calculate delivery time
                    region = order['shipping_region'] or 'Santiago'
                    delivery_days = generate_delivery_time(region)
                    delivered_at = current_date + timedelta(days=delivery_days)
                    
                    # Create shipment
                    self.db.execute_query(
                        """INSERT INTO shipment (
                            sales_order_id, status, carrier, tracking_number, 
                            shipping_cost, shipped_at, delivered_at
                        ) VALUES (?, 'SHIPPED', ?, ?, ?, ?, ?)""",
                        (order['id'], carrier, tracking_number, 
                         shipping_cost, current_date.isoformat(), delivered_at.isoformat())
                    )
                    
                    # Update order status
                    self.db.execute_query(
                        "UPDATE sales_order SET status = 'SHIPPED' WHERE id = ?",
                        (order['id'],)
                    )
                    
                    stats['processed'] += 1
                    
                except Exception as e:
                    print(f"Error processing order: {e}")
                    stats['skipped'] += 1
            else:
                stats['skipped'] += 1
        
        self.db.connect().commit()
        return stats
