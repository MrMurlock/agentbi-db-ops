"""Export functionality for database data to Excel/CSV formats."""

import pandas as pd
from pathlib import Path
from typing import Optional, List, Dict, Any
from datetime import datetime

from ops_db.database import DatabaseManager


class DataExporter:
    """Export database data to Excel or CSV formats."""

    def __init__(self, db_manager: DatabaseManager):
        """Initialize data exporter.

        Args:
            db_manager: Database manager instance
        """
        self.db = db_manager

    def export_to_excel(
        self,
        output_path: str = "ops_db_export.xlsx",
        tables: Optional[List[str]] = None,
        include_queries: Optional[Dict[str, str]] = None
    ) -> str:
        """Export database data to Excel file.

        Args:
            output_path: Path for output Excel file
            tables: List of tables to export (None for all main tables)
            include_queries: Dictionary of {sheet_name: SQL query} for custom exports

        Returns:
            Path to generated Excel file
        """
        if tables is None:
            tables = [
                'category', 'supplier', 'product', 'product_supplier',
                'customer', 'sales_order', 'sales_order_item', 'payment',
                'shipment', 'purchase_order', 'purchase_order_item',
                'warehouse', 'goods_receipt', 'stock', 'stock_movement',
                'return_order', 'return_item'
            ]
        
        with pd.ExcelWriter(output_path, engine='openpyxl') as writer:
            # Export tables
            for table in tables:
                if self.db.table_exists(table):
                    df = self._table_to_dataframe(table)
                    if not df.empty:
                        df.to_excel(writer, sheet_name=table[:31], index=False)  # Excel sheet name max 31 chars
            
            # Export custom queries
            if include_queries:
                for sheet_name, query in include_queries.items():
                    df = self._query_to_dataframe(query)
                    if not df.empty:
                        df.to_excel(writer, sheet_name=sheet_name[:31], index=False)
        
        return output_path

    def export_to_csv(
        self,
        output_dir: str = "csv_exports",
        tables: Optional[List[str]] = None,
        include_queries: Optional[Dict[str, str]] = None
    ) -> List[str]:
        """Export database data to CSV files.

        Args:
            output_dir: Directory for CSV files
            tables: List of tables to export (None for all main tables)
            include_queries: Dictionary of {filename: SQL query} for custom exports

        Returns:
            List of paths to generated CSV files
        """
        output_path = Path(output_dir)
        output_path.mkdir(parents=True, exist_ok=True)
        
        if tables is None:
            tables = [
                'category', 'supplier', 'product', 'product_supplier',
                'customer', 'sales_order', 'sales_order_item', 'payment',
                'shipment', 'purchase_order', 'purchase_order_item',
                'warehouse', 'goods_receipt', 'stock', 'stock_movement',
                'return_order', 'return_item'
            ]
        
        generated_files = []
        
        # Export tables
        for table in tables:
            if self.db.table_exists(table):
                df = self._table_to_dataframe(table)
                if not df.empty:
                    file_path = output_path / f"{table}.csv"
                    df.to_csv(file_path, index=False)
                    generated_files.append(str(file_path))
        
        # Export custom queries
        if include_queries:
            for filename, query in include_queries.items():
                df = self._query_to_dataframe(query)
                if not df.empty:
                    file_path = output_path / f"{filename}.csv"
                    df.to_csv(file_path, index=False)
                    generated_files.append(str(file_path))
        
        return generated_files

    def export_bi_dashboard_data(
        self,
        output_path: str = "bi_dashboard_data.xlsx"
    ) -> str:
        """Export data specifically formatted for BI dashboards.

        Args:
            output_path: Path for output Excel file

        Returns:
            Path to generated Excel file
        """
        bi_queries = {
            'Orders_Summary': """
                SELECT 
                    DATE(created_at) as order_date,
                    channel,
                    status,
                    COUNT(*) as order_count,
                    SUM(total_amount) as total_revenue,
                    SUM(subtotal) as total_subtotal,
                    SUM(discount_amount) as total_discount,
                    SUM(tax_amount) as total_tax,
                    SUM(shipping_amount) as total_shipping,
                    AVG(total_amount) as avg_order_value
                FROM sales_order
                GROUP BY DATE(created_at), channel, status
                ORDER BY order_date
            """,
            
            'Sales_by_Product': """
                SELECT 
                    p.name as product_name,
                    p.brand,
                    p.category_id,
                    c.name as category,
                    SUM(oi.quantity) as total_quantity_sold,
                    SUM(oi.total) as total_revenue,
                    SUM(oi.subtotal) as total_subtotal,
                    AVG(oi.unit_price) as avg_unit_price,
                    COUNT(DISTINCT oi.sales_order_id) as order_count
                FROM sales_order_item oi
                JOIN product p ON oi.product_id = p.id
                JOIN category c ON p.category_id = c.id
                GROUP BY p.id, p.name, p.brand, p.category_id, c.name
                ORDER BY total_revenue DESC
            """,
            
            'Sales_by_Region': """
                SELECT 
                    shipping_region as region,
                    shipping_commune as commune,
                    COUNT(*) as order_count,
                    SUM(total_amount) as total_revenue,
                    AVG(total_amount) as avg_order_value,
                    COUNT(DISTINCT customer_id) as unique_customers
                FROM sales_order
                WHERE shipping_region IS NOT NULL
                GROUP BY shipping_region, shipping_commune
                ORDER BY total_revenue DESC
            """,
            
            'Monthly_Sales_Trend': """
                SELECT 
                    strftime('%Y-%m', created_at) as year_month,
                    COUNT(*) as order_count,
                    SUM(total_amount) as total_revenue,
                    SUM(subtotal) as total_subtotal,
                    AVG(total_amount) as avg_order_value,
                    COUNT(DISTINCT customer_id) as unique_customers
                FROM sales_order
                GROUP BY strftime('%Y-%m', created_at)
                ORDER BY year_month
            """,
            
            'Payment_Methods': """
                SELECT 
                    method,
                    status,
                    COUNT(*) as transaction_count,
                    SUM(amount) as total_amount,
                    AVG(amount) as avg_amount
                FROM payment
                GROUP BY method, status
                ORDER BY transaction_count DESC
            """,
            
            'Inventory_Status': """
                SELECT 
                    p.name as product_name,
                    p.brand,
                    c.name as category,
                    w.name as warehouse,
                    s.quantity_on_hand,
                    s.quantity_reserved,
                    s.quantity_on_hand - s.quantity_reserved as available_quantity,
                    p.price as unit_price,
                    (s.quantity_on_hand * p.price) as inventory_value
                FROM stock s
                JOIN product p ON s.product_id = p.id
                JOIN warehouse w ON s.warehouse_id = w.id
                JOIN category c ON p.category_id = c.id
                WHERE s.quantity_on_hand > 0
                ORDER BY inventory_value DESC
            """,
            
            'Carrier_Performance': """
                SELECT 
                    carrier,
                    COUNT(*) as shipment_count,
                    SUM(CASE WHEN status = 'DELIVERED' THEN 1 ELSE 0 END) as delivered_count,
                    SUM(CASE WHEN status = 'DELIVERED' THEN 1 ELSE 0 END) * 100.0 / COUNT(*) as delivery_rate,
                    AVG(shipping_cost) as avg_shipping_cost,
                    SUM(shipping_cost) as total_shipping_cost
                FROM shipment
                GROUP BY carrier
                ORDER BY shipment_count DESC
            """,
            
            'Returns_Analysis': """
                SELECT 
                    ro.return_number,
                    ro.status as return_status,
                    ro.reason,
                    COUNT(ri.id) as items_returned,
                    SUM(ri.quantity) as total_quantity_returned,
                    SUM(ri.refund_amount) as total_refund_amount,
                    ri.condition as item_condition,
                    strftime('%Y-%m', ro.created_at) as return_month
                FROM return_order ro
                JOIN return_item ri ON ro.id = ri.return_order_id
                GROUP BY ro.id, ro.return_number, ro.status, ro.reason, ri.condition, strftime('%Y-%m', ro.created_at)
                ORDER BY ro.created_at
            """,
            
            'Customer_Segmentation': """
                SELECT 
                    customer_id,
                    COUNT(*) as order_count,
                    SUM(total_amount) as total_spent,
                    AVG(total_amount) as avg_order_value,
                    MIN(created_at) as first_order_date,
                    MAX(created_at) as last_order_date,
                    julianday(MAX(created_at)) - julianday(MIN(created_at)) as days_as_customer,
                    CASE 
                        WHEN COUNT(*) = 1 THEN 'One-time'
                        WHEN COUNT(*) <= 5 THEN 'Occasional'
                        WHEN COUNT(*) <= 10 THEN 'Regular'
                        ELSE 'Loyal'
                    END as customer_segment
                FROM sales_order
                WHERE customer_id IS NOT NULL
                GROUP BY customer_id
                ORDER BY total_spent DESC
            """,
            
            'Product_Margin_Analysis': """
                SELECT 
                    p.name as product_name,
                    p.brand,
                    c.name as category,
                    p.cost as unit_cost,
                    p.price as selling_price,
                    (p.price - p.cost) as margin_amount,
                    ((p.price - p.cost) / p.price * 100) as margin_percentage,
                    SUM(oi.quantity) as total_sold,
                    SUM(oi.quantity * (p.price - p.cost)) as total_margin_generated
                FROM product p
                JOIN category c ON p.category_id = c.id
                JOIN sales_order_item oi ON p.id = oi.product_id
                GROUP BY p.id, p.name, p.brand, c.name, p.cost, p.price
                ORDER BY total_margin_generated DESC
            """,
            
            'Daily_Order_Statistics': """
                SELECT 
                    DATE(created_at) as order_date,
                    COUNT(*) as order_count,
                    SUM(total_amount) as total_revenue,
                    AVG(total_amount) as avg_order_value,
                    COUNT(DISTINCT customer_id) as unique_customers,
                    SUM(CASE WHEN channel = 'ONLINE' THEN 1 ELSE 0 END) as online_orders,
                    SUM(CASE WHEN channel = 'STORE' THEN 1 ELSE 0 END) as store_orders
                FROM sales_order
                GROUP BY DATE(created_at)
                ORDER BY order_date
            """
        }
        
        return self.export_to_excel(output_path, include_queries=bi_queries)

    def _table_to_dataframe(self, table: str) -> pd.DataFrame:
        """Convert table to pandas DataFrame.

        Args:
            table: Table name

        Returns:
            DataFrame with table data
        """
        query = f"SELECT * FROM {table}"
        return self._query_to_dataframe(query)

    def _query_to_dataframe(self, query: str) -> pd.DataFrame:
        """Execute query and return DataFrame.

        Args:
            query: SQL query

        Returns:
            DataFrame with query results
        """
        result = self.db.execute_query(query, fetch=True)
        if result:
            return pd.DataFrame([dict(row) for row in result])
        return pd.DataFrame()

    def export_summary_report(
        self,
        output_path: str = "summary_report.xlsx"
    ) -> str:
        """Export a summary report with key metrics.

        Args:
            output_path: Path for output Excel file

        Returns:
            Path to generated Excel file
        """
        summary_queries = {
            'Executive_Summary': """
                SELECT 
                    'Total Orders' as metric,
                    COUNT(*) as value
                FROM sales_order
                UNION ALL
                SELECT 
                    'Total Revenue',
                    SUM(total_amount)
                FROM sales_order
                UNION ALL
                SELECT 
                    'Total Customers',
                    COUNT(DISTINCT customer_id)
                FROM sales_order
                WHERE customer_id IS NOT NULL
                UNION ALL
                SELECT 
                    'Total Products',
                    COUNT(*)
                FROM product
                UNION ALL
                SELECT 
                    'Total Suppliers',
                    COUNT(*)
                FROM supplier
                UNION ALL
                SELECT 
                    'Average Order Value',
                    AVG(total_amount)
                FROM sales_order
            """,
            
            'Top_10_Products': """
                SELECT 
                    p.name as product_name,
                    p.brand,
                    SUM(oi.quantity) as total_sold,
                    SUM(oi.total) as total_revenue
                FROM sales_order_item oi
                JOIN product p ON oi.product_id = p.id
                GROUP BY p.id, p.name, p.brand
                ORDER BY total_revenue DESC
                LIMIT 10
            """,
            
            'Top_10_Customers': """
                SELECT 
                    c.first_name || ' ' || c.last_name as customer_name,
                    c.region,
                    COUNT(so.id) as order_count,
                    SUM(so.total_amount) as total_spent
                FROM sales_order so
                JOIN customer c ON so.customer_id = c.id
                GROUP BY c.id, c.first_name, c.last_name, c.region
                ORDER BY total_spent DESC
                LIMIT 10
            """,
            
            'Monthly_Performance': """
                SELECT 
                    strftime('%Y-%m', created_at) as month,
                    COUNT(*) as orders,
                    SUM(total_amount) as revenue,
                    AVG(total_amount) as avg_order_value
                FROM sales_order
                GROUP BY strftime('%Y-%m', created_at)
                ORDER BY month
            """
        }
        
        return self.export_to_excel(output_path, include_queries=summary_queries)

    def get_export_statistics(self) -> Dict[str, Any]:
        """Get statistics about what can be exported.

        Returns:
            Dictionary with export statistics
        """
        main_tables = [
            'category', 'supplier', 'product', 'product_supplier',
            'customer', 'sales_order', 'sales_order_item', 'payment',
            'shipment', 'purchase_order', 'purchase_order_item',
            'warehouse', 'goods_receipt', 'stock', 'stock_movement',
            'return_order', 'return_item'
        ]
        
        table_stats = {}
        for table in main_tables:
            if self.db.table_exists(table):
                table_stats[table] = self.db.get_table_count(table)
        
        return {
            'available_tables': table_stats,
            'total_records': sum(table_stats.values()),
            'database_size_mb': self._get_database_size()
        }

    def _get_database_size(self) -> float:
        """Get database file size in MB.

        Returns:
            Database size in megabytes
        """
        db_path = Path(self.db.db_path)
        if db_path.exists():
            size_bytes = db_path.stat().st_size
            return size_bytes / (1024 * 1024)
        return 0.0
