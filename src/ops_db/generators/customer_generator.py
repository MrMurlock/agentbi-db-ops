"""Customer data generator."""

import random
from typing import List, Dict, Any
from datetime import datetime

from ops_db.config import TARGET_CUSTOMERS
from ops_db.data import (
    generate_customer_profile, get_random_region, get_random_commune,
    generate_chilean_rut, get_chilean_phone_number
)


class CustomerGenerator:
    """Generates customer data with Chilean context."""

    def __init__(self, db_manager):
        """Initialize customer generator.

        Args:
            db_manager: Database manager instance
        """
        self.db = db_manager
        self.customer_map = {}  # Maps RUT to customer ID

    def generate_customers(self, count: int = None) -> List[int]:
        """Generate customer records.

        Args:
            count: Number of customers to generate (default from config)

        Returns:
            List of customer IDs
        """
        if count is None:
            count = TARGET_CUSTOMERS
        
        customers = []
        
        for i in range(count):
            profile = generate_customer_profile()
            
            customer = {
                'first_name': profile['first_name'],
                'last_name': profile['last_name'],
                'tax_id': profile['tax_id'],
                'email': profile['email'],
                'phone': profile['phone'],
                'address': profile['address'],
                'commune': profile['commune'],
                'city': profile['city'],
                'region': profile['region'],
                'postal_code': profile['postal_code'],
                'country': profile['country'],
                'created_at': datetime.now().isoformat(),
                'updated_at': datetime.now().isoformat()
            }
            customers.append(customer)
        
        # Insert customers
        self.db.execute_batch_insert(
            'customer',
            ['first_name', 'last_name', 'tax_id', 'email', 'phone', 'address',
             'commune', 'city', 'region', 'postal_code', 'country', 'created_at', 'updated_at'],
            customers
        )
        
        # Fetch and map customer IDs
        result = self.db.execute_query("SELECT id, tax_id FROM customer", fetch=True)
        for row in result:
            self.customer_map[row['tax_id']] = row['id']
        
        return list(self.customer_map.values())

    def get_random_customer(self) -> Dict[str, Any]:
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

    def get_customer_by_rut(self, rut: str) -> Dict[str, Any]:
        """Get customer by RUT.

        Args:
            rut: Customer RUT

        Returns:
            Customer data dictionary
        """
        result = self.db.execute_query(
            "SELECT * FROM customer WHERE tax_id = ?",
            (rut,),
            fetch=True
        )
        if result:
            return dict(result[0])
        return {}

    def get_customers_by_region(self, region: str) -> List[Dict[str, Any]]:
        """Get customers by region.

        Args:
            region: Region name

        Returns:
            List of customer dictionaries
        """
        result = self.db.execute_query(
            "SELECT * FROM customer WHERE region = ?",
            (region,),
            fetch=True
        )
        return [dict(row) for row in result]

    def get_region_distribution(self) -> Dict[str, int]:
        """Get customer distribution by region.

        Returns:
            Dictionary mapping region names to customer counts
        """
        result = self.db.execute_query(
            "SELECT region, COUNT(*) as count FROM customer GROUP BY region",
            fetch=True
        )
        return {row['region']: row['count'] for row in result}

    def get_customer_count(self) -> int:
        """Get total customer count.

        Returns:
            Number of customers
        """
        return self.db.get_table_count('customer')

    def generate_guest_customer(self) -> Dict[str, Any]:
        """Generate a guest customer profile (no database record).

        Returns:
            Customer profile dictionary
        """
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

    def update_customer_timestamp(self, customer_id: int) -> None:
        """Update customer timestamp.

        Args:
            customer_id: Customer ID
        """
        self.db.update_timestamp('customer', customer_id)
