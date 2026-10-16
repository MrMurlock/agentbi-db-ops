"""Order data generator with seasonal patterns, growth trends, and anomalies."""

import random
from typing import List, Dict, Any, Optional
from datetime import datetime, timedelta
from collections import defaultdict

from ops_db.config import (
    START_DATE, END_DATE, TARGET_ORDERS, ORDER_ITEM_QUANTITY_RANGE,
    ORDER_ITEMS_RANGE, DISCOUNT_PROBABILITY, DISCOUNT_RANGE,
    SHIPPING_COST_RANGE, FREE_SHIPPING_THRESHOLD, PAYMENT_METHODS,
    ORDER_CHANNELS, DEFAULT_TAX_RATE, RETURN_PROBABILITY,
    RETURN_REASON_PROBABILITY, RETURN_CONDITION_PROBABILITY,
    ANOMALY_PROBABILITY, ANOMALY_TYPES
)
from ops_db.utils import (
    calculate_seasonal_multiplier, calculate_growth_multiplier,
    generate_daily_order_target, weighted_choice, generate_order_number,
    calculate_gross_margin, generate_price_with_tax, apply_anomaly,
    clean_old_anomalies, clamp
)


class OrderGenerator:
    """Generates order data with seasonal patterns, growth trends, and anomalies."""

    def __init__(self, db_manager):
        """Initialize order generator.

        Args:
            db_manager: Database manager instance
        """
        self.db = db_manager
        self.order_map = {}  # Maps order number to order ID
        self.daily_order_counts = defaultdict(int)
        self.anomalies = []

    def generate_orders_for_period(
        self,
        start_date: datetime = None,
        end_date: datetime = None,
        target_orders: int = None,
        inject_anomalies: bool = True
    ) -> Dict[str, int]:
        """Generate orders for the specified time period.

        Args:
            start_date: Start date (default from config)
            end_date: End date (default from config)
            target_orders: Target number of orders (default from config)
            inject_anomalies: Whether to inject anomalies

        Returns:
            Dictionary with generation statistics
        """
        if start_date is None:
            start_date = START_DATE
        if end_date is None:
            end_date = END_DATE
        if target_orders is None:
            target_orders = TARGET_ORDERS

        stats = {
            'total_orders': 0,
            'total_items': 0,
            'total_payments': 0,
            'total_returns': 0,
            'days_processed': 0,
            'anomalies_injected': 0
        }

        # Calculate base daily orders
        total_days = (end_date - start_date).days
        base_daily_orders = target_orders / total_days

        current_date = start_date
        
        while current_date <= end_date:
            # Clean old anomalies
            clean_old_anomalies(self.anomalies, current_date)
            
            # Try to inject anomaly
            if inject_anomalies:
                new_anomaly = apply_anomaly(current_date, self.anomalies, ANOMALY_TYPES)
                if new_anomaly:
                    stats['anomalies_injected'] += 1
            
            # Calculate target orders for this day
            daily_target = generate_daily_order_target(
                base_daily_orders,
                current_date,
                start_date,
                self.anomalies
            )
            
            # Generate orders for this day
            if daily_target > 0:
                day_orders = self._generate_orders_for_day(
                    current_date,
                    daily_target
                )
                stats['total_orders'] += day_orders['orders']
                stats['total_items'] += day_orders['items']
                stats['total_payments'] += day_orders['payments']
                stats['total_returns'] += day_orders['returns']
            
            self.daily_order_counts[current_date] = daily_target
            stats['days_processed'] += 1
            current_date += timedelta(days=1)

        return stats

    def _generate_orders_for_day(self, date: datetime, target_count: int) -> Dict[str, int]:
        """Generate orders for a specific day.

        Args:
            date: Date to generate orders for
            target_count: Target number of orders

        Returns:
            Dictionary with day's statistics
        """
        stats = {'orders': 0, 'items': 0, 'payments': 0, 'returns': 0}
        
        for _ in range(target_count):
            order_id = self._generate_single_order(date)
            if order_id:
                stats['orders'] += 1
                
                # Generate order items
                item_count = self._generate_order_items(order_id, date)
                stats['items'] += item_count
                
                # Generate payment
                payment_id = self._generate_payment(order_id, date)
                if payment_id:
                    stats['payments'] += 1
                
                # Generate return (based on probability)
                if random.random() < RETURN_PROBABILITY:
                    return_count = self._generate_return(order_id, date)
                    stats['returns'] += return_count
        
        return stats

    def _generate_single_order(self, date: datetime) -> Optional[int]:
        """Generate a single sales order.

        Args:
            date: Order date

        Returns:
            Order ID or None if generation failed
        """
        # Get customer (random from DB or guest)
        if random.random() < 0.7:  # 70% registered customers
            customer = self._get_random_customer()
            customer_id = customer.get('id') if customer else None
            customer_snapshot = self._create_customer_snapshot(customer) if customer else None
        else:
            customer_id = None
            customer_snapshot = self._generate_guest_customer()
        
        # Get channel
        channel = weighted_choice(ORDER_CHANNELS)
        
        # Generate order number
        order_number = generate_order_number()
        
        # Calculate order totals (will be updated when items are added)
        order = {
            'order_number': order_number,
            'customer_id': customer_id,
            'channel': channel,
            'status': 'PENDING',
            'currency': 'CLP',
            'subtotal': 0,
            'discount_amount': 0,
            'tax_amount': 0,
            'shipping_amount': 0,
            'total_amount': 0,
            'customer_name': customer_snapshot.get('name') if customer_snapshot else None,
            'customer_tax_id': customer_snapshot.get('tax_id') if customer_snapshot else None,
            'customer_email': customer_snapshot.get('email') if customer_snapshot else None,
            'customer_phone': customer_snapshot.get('phone') if customer_snapshot else None,
            'shipping_address': customer_snapshot.get('address') if customer_snapshot else None,
            'shipping_commune': customer_snapshot.get('commune') if customer_snapshot else None,
            'shipping_city': customer_snapshot.get('city') if customer_snapshot else None,
            'shipping_region': customer_snapshot.get('region') if customer_snapshot else None,
            'shipping_postal_code': customer_snapshot.get('postal_code') if customer_snapshot else None,
            'shipping_country': customer_snapshot.get('country') if customer_snapshot else None,
            'created_at': date.isoformat(),
            'paid_at': None,
            'cancelled_at': None
        }
        
        # Insert order
        try:
            self.db.execute_query(
                """INSERT INTO sales_order (
                    order_number, customer_id, channel, status, currency,
                    subtotal, discount_amount, tax_amount, shipping_amount, total_amount,
                    customer_name, customer_tax_id, customer_email, customer_phone,
                    shipping_address, shipping_commune, shipping_city, shipping_region,
                    shipping_postal_code, shipping_country, created_at, paid_at, cancelled_at
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)""",
                (
                    order['order_number'], order['customer_id'], order['channel'],
                    order['status'], order['currency'], order['subtotal'],
                    order['discount_amount'], order['tax_amount'], order['shipping_amount'],
                    order['total_amount'], order['customer_name'], order['customer_tax_id'],
                    order['customer_email'], order['customer_phone'], order['shipping_address'],
                    order['shipping_commune'], order['shipping_city'], order['shipping_region'],
                    order['shipping_postal_code'], order['shipping_country'],
                    order['created_at'], order['paid_at'], order['cancelled_at']
                )
            )
            self.db.connect().commit()
            
            order_id = self.db.get_last_insert_id()
            self.order_map[order_number] = order_id
            return order_id
            
        except Exception as e:
            print(f"Error generating order: {e}")
            return None

    def _create_customer_snapshot(self, customer: Dict[str, Any]) -> Dict[str, Any]:
        """Create customer snapshot for order.

        Args:
            customer: Customer data

        Returns:
            Customer snapshot dictionary
        """
        return {
            'name': f"{customer.get('first_name', '')} {customer.get('last_name', '')}",
            'tax_id': customer.get('tax_id'),
            'email': customer.get('email'),
            'phone': customer.get('phone'),
            'address': customer.get('address'),
            'commune': customer.get('commune'),
            'city': customer.get('city'),
            'region': customer.get('region'),
            'postal_code': customer.get('postal_code'),
            'country': customer.get('country', 'Chile')
        }

    def _generate_order_items(self, order_id: int, date: datetime) -> int:
        """Generate order items for an order.

        Args:
            order_id: Order ID
            date: Order date

        Returns:
            Number of items generated
        """
        # Get random products
        from ops_db.generators.catalog_generator import CatalogGenerator
        catalog_generator = CatalogGenerator(self.db)
        
        num_items = random.randint(*ORDER_ITEMS_RANGE)
        subtotal = 0
        tax_amount = 0
        discount_amount = 0
        
        # Get products to avoid duplicates
        all_products = []
        for _ in range(num_items):
            product = catalog_generator.get_random_product()
            if product:
                all_products.append(product)
        
        if not all_products:
            return 0
        
        for product in all_products[:num_items]:
            quantity = random.randint(*ORDER_ITEM_QUANTITY_RANGE)
            unit_price = product['price']
            unit_cost = product['cost']
            
            # Calculate line totals
            line_subtotal = quantity * unit_price
            line_tax = line_subtotal * DEFAULT_TAX_RATE
            line_total = line_subtotal + line_tax
            
            # Apply discount (per order, not per item)
            item_discount = 0
            
            item = {
                'sales_order_id': order_id,
                'product_id': product['id'],
                'quantity': quantity,
                'unit_price': unit_price,
                'discount_amount': item_discount,
                'tax_amount': line_tax,
                'subtotal': line_subtotal,
                'total': line_total,
                'unit_cost': unit_cost
            }
            
            try:
                self.db.execute_query(
                    """INSERT INTO sales_order_item (
                        sales_order_id, product_id, quantity, unit_price,
                        discount_amount, tax_amount, subtotal, total, unit_cost
                    ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)""",
                    (item['sales_order_id'], item['product_id'], item['quantity'],
                     item['unit_price'], item['discount_amount'], item['tax_amount'],
                     item['subtotal'], item['total'], item['unit_cost'])
                )
                
                subtotal += line_subtotal
                tax_amount += line_tax
                
            except Exception as e:
                print(f"Error generating order item: {e}")
        
        # Update order totals
        if subtotal > 0:
            # Apply order-level discount
            if random.random() < DISCOUNT_PROBABILITY:
                discount_rate = random.uniform(*DISCOUNT_RANGE)
                discount_amount = subtotal * discount_rate
                subtotal -= discount_amount
                tax_amount = subtotal * DEFAULT_TAX_RATE
            
            # Calculate shipping
            shipping_amount = random.randint(*SHIPPING_COST_RANGE)
            if subtotal >= FREE_SHIPPING_THRESHOLD:
                shipping_amount = 0
            
            total_amount = subtotal + tax_amount + shipping_amount
            
            # Update order
            self.db.execute_query(
                """UPDATE sales_order 
                   SET subtotal = ?, discount_amount = ?, tax_amount = ?,
                       shipping_amount = ?, total_amount = ?, status = 'CONFIRMED'
                   WHERE id = ?""",
                (subtotal, discount_amount, tax_amount, shipping_amount, total_amount, order_id)
            )
            self.db.connect().commit()
        
        return num_items

    def _generate_payment(self, order_id: int, date: datetime) -> Optional[int]:
        """Generate payment for an order.

        Args:
            order_id: Order ID
            date: Payment date

        Returns:
            Payment ID or None
        """
        # Get order total
        result = self.db.execute_query(
            "SELECT total_amount FROM sales_order WHERE id = ?",
            (order_id,),
            fetch=True
        )
        
        if not result:
            return None
        
        total_amount = result[0]['total_amount']
        if total_amount <= 0:
            return None
        
        # Get payment method
        method = weighted_choice(PAYMENT_METHODS)
        
        # Generate transaction ID
        transaction_id = f"TXN-{datetime.now().strftime('%Y%m%d%H%M%S')}-{random.randint(1000, 9999)}"
        
        # Payment is typically processed within minutes to hours
        payment_delay = timedelta(minutes=random.randint(5, 120))
        paid_at = (date + payment_delay).isoformat()
        
        payment = {
            'sales_order_id': order_id,
            'method': method,
            'status': 'PAID',
            'amount': total_amount,
            'transaction_id': transaction_id,
            'paid_at': paid_at,
            'created_at': date.isoformat()
        }
        
        try:
            self.db.execute_query(
                """INSERT INTO payment (
                    sales_order_id, method, status, amount, transaction_id, paid_at, created_at
                ) VALUES (?, ?, ?, ?, ?, ?, ?)""",
                (payment['sales_order_id'], payment['method'], payment['status'],
                 payment['amount'], payment['transaction_id'], payment['paid_at'],
                 payment['created_at'])
            )
            
            # Update order status
            self.db.execute_query(
                "UPDATE sales_order SET status = 'PAID', paid_at = ? WHERE id = ?",
                (paid_at, order_id)
            )
            self.db.connect().commit()
            
            return self.db.get_last_insert_id()
            
        except Exception as e:
            print(f"Error generating payment: {e}")
            return None

    def _generate_return(self, order_id: int, date: datetime) -> int:
        """Generate return for an order.

        Args:
            order_id: Order ID
            date: Return date

        Returns:
            Number of return items generated
        """
        # Get order items
        result = self.db.execute_query(
            "SELECT id, product_id, quantity, total FROM sales_order_item WHERE sales_order_id = ?",
            (order_id,),
            fetch=True
        )
        
        if not result:
            return 0
        
        # Generate return order
        return_number = f"RET-{datetime.now().strftime('%Y%m%d%H%M%S')}-{random.randint(1000, 9999)}"
        
        # Get customer ID from order
        order_result = self.db.execute_query(
            "SELECT customer_id FROM sales_order WHERE id = ?",
            (order_id,),
            fetch=True
        )
        customer_id = order_result[0]['customer_id'] if order_result else None
        
        # Select return reason
        reason = weighted_choice(RETURN_REASON_PROBABILITY)
        
        # Return is typically processed within days to weeks
        return_delay = timedelta(days=random.randint(1, 30))
        created_at = (date + return_delay).isoformat()
        
        try:
            self.db.execute_query(
                """INSERT INTO return_order (
                    return_number, sales_order_id, customer_id, status, reason, created_at
                ) VALUES (?, ?, ?, 'REQUESTED', ?, ?)""",
                (return_number, order_id, customer_id, reason, created_at)
            )
            
            return_order_id = self.db.get_last_insert_id()
            
            # Select random items to return (1-2 items max)
            items_to_return = random.sample(result, min(random.randint(1, 2), len(result)))
            
            for item in items_to_return:
                # Return partial quantity
                return_quantity = max(1, int(item['quantity'] * random.uniform(0.3, 0.8)))
                refund_amount = (item['total'] / item['quantity']) * return_quantity
                condition = weighted_choice(RETURN_CONDITION_PROBABILITY)
                
                self.db.execute_query(
                    """INSERT INTO return_item (
                        return_order_id, sales_order_item_id, product_id, quantity, refund_amount, condition
                    ) VALUES (?, ?, ?, ?, ?, ?)""",
                    (return_order_id, item['id'], item['product_id'], return_quantity, refund_amount, condition)
                )
            
            self.db.connect().commit()
            return len(items_to_return)
            
        except Exception as e:
            print(f"Error generating return: {e}")
            return 0

    def _get_random_customer(self) -> Dict[str, Any]:
        """Get a random customer from the database.

        Returns:
            Customer data dictionary
        """
        result = self.db.execute_query(
            "SELECT * FROM customer ORDER BY RANDOM() LIMIT 1",
            fetch=True
        )
        if result:
            return dict(result[0])
        return {}

    def _generate_guest_customer(self) -> Dict[str, Any]:
        """Generate a guest customer profile.

        Returns:
            Customer profile dictionary
        """
        from ops_db.data import generate_customer_profile
        profile = generate_customer_profile()
        return {
            'name': f"{profile['first_name']} {profile['last_name']}",
            'tax_id': profile['tax_id'],
            'email': profile['email'],
            'phone': profile['phone'],
            'address': profile['address'],
            'commune': profile['commune'],
            'city': profile['city'],
            'region': profile['region'],
            'postal_code': profile['postal_code'],
            'country': profile['country']
        }

    def get_order_statistics(self) -> Dict[str, Any]:
        """Get order generation statistics.

        Returns:
            Dictionary with order statistics
        """
        total_orders = self.db.get_table_count('sales_order')
        total_items = self.db.get_table_count('sales_order_item')
        total_payments = self.db.get_table_count('payment')
        total_returns = self.db.get_table_count('return_order')
        
        # Get channel distribution
        channel_result = self.db.execute_query(
            "SELECT channel, COUNT(*) as count FROM sales_order GROUP BY channel",
            fetch=True
        )
        channel_dist = {row['channel']: row['count'] for row in channel_result}
        
        # Get payment method distribution
        payment_result = self.db.execute_query(
            "SELECT method, COUNT(*) as count FROM payment GROUP BY method",
            fetch=True
        )
        payment_dist = {row['method']: row['count'] for row in payment_result}
        
        return {
            'total_orders': total_orders,
            'total_items': total_items,
            'total_payments': total_payments,
            'total_returns': total_returns,
            'channel_distribution': channel_dist,
            'payment_distribution': payment_dist
        }

    def get_daily_order_distribution(self) -> Dict[str, int]:
        """Get daily order distribution.

        Returns:
            Dictionary mapping dates to order counts
        """
        result = self.db.execute_query(
            "SELECT DATE(created_at) as date, COUNT(*) as count FROM sales_order GROUP BY DATE(created_at)",
            fetch=True
        )
        return {row['date']: row['count'] for row in result}

    def get_anomaly_summary(self) -> List[Dict[str, Any]]:
        """Get summary of injected anomalies.

        Returns:
            List of anomaly information
        """
        return [
            {
                'type': anomaly['type'],
                'start_date': anomaly['start_date'].isoformat(),
                'end_date': anomaly['end_date'].isoformat(),
                'multiplier': anomaly['multiplier']
            }
            for anomaly in self.anomalies
        ]
