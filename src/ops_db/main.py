"""Main orchestration script for database generation."""

import argparse
import sys
from pathlib import Path
from datetime import datetime
from typing import Optional

from ops_db.database import DatabaseManager
from ops_db.generators import (
    CatalogGenerator,
    CustomerGenerator,
    OrderGenerator,
    InventoryGenerator,
    FulfillmentGenerator
)
from ops_db.export import DataExporter
from ops_db.config import (
    START_DATE, END_DATE, TARGET_ORDERS, TARGET_CUSTOMERS,
    TARGET_PRODUCTS, TARGET_SUPPLIERS
)


class DataGenerationOrchestrator:
    """Orchestrates the complete data generation process."""

    def __init__(
        self,
        db_path: str = "ops_db.sqlite",
        schema_path: Optional[str] = None
    ):
        """Initialize the orchestrator.

        Args:
            db_path: Path to SQLite database file
            schema_path: Path to schema SQL file (optional)
        """
        self.db_path = db_path
        self.schema_path = schema_path or self._get_default_schema_path()
        self.db = DatabaseManager(db_path)

    def _get_default_schema_path(self) -> str:
        """Get default schema path.

        Returns:
            Path to schema file
        """
        # Get the directory where this script is located
        script_dir = Path(__file__).parent
        return str(script_dir / "schema.sql")

    def generate_all(
        self,
        start_date: datetime = None,
        end_date: datetime = None,
        target_orders: int = None,
        target_customers: int = None,
        target_products: int = None,
        target_suppliers: int = None,
        inject_anomalies: bool = True,
        export_excel: bool = False,
        export_csv: bool = False,
        export_bi: bool = False,
        export_summary: bool = False,
        verbose: bool = True
    ) -> dict:
        """Generate all data for the database.

        Args:
            start_date: Start date for data generation
            end_date: End date for data generation
            target_orders: Target number of orders
            target_customers: Target number of customers
            target_products: Target number of products
            target_suppliers: Target number of suppliers
            inject_anomalies: Whether to inject anomalies
            verbose: Whether to print progress

        Returns:
            Dictionary with generation statistics
        """
        if start_date is None:
            start_date = START_DATE
        if end_date is None:
            end_date = END_DATE
        if target_orders is None:
            target_orders = TARGET_ORDERS
        if target_customers is None:
            target_customers = TARGET_CUSTOMERS
        if target_products is None:
            target_products = TARGET_PRODUCTS
        if target_suppliers is None:
            target_suppliers = TARGET_SUPPLIERS

        stats = {
            'start_date': start_date.isoformat(),
            'end_date': end_date.isoformat(),
            'configuration': {
                'target_orders': target_orders,
                'target_customers': target_customers,
                'target_products': target_products,
                'target_suppliers': target_suppliers,
                'inject_anomalies': inject_anomalies,
                'export_excel': export_excel,
                'export_csv': export_csv,
                'export_bi': export_bi,
                'export_summary': export_summary
            },
            'results': {}
        }

        if verbose:
            print(f"🚀 Starting data generation...")
            print(f"📅 Date range: {start_date.date()} to {end_date.date()}")
            print(f"🎯 Target orders: {target_orders}")
            print(f"👥 Target customers: {target_customers}")
            print(f"📦 Target products: {target_products}")
            print(f"🏭 Target suppliers: {target_suppliers}")
            print(f"⚠️  Anomalies: {'Enabled' if inject_anomalies else 'Disabled'}")
            print()

        try:
            # Step 1: Initialize database schema
            if verbose:
                print("📋 Step 1: Initializing database schema...")
            self._initialize_schema()
            if verbose:
                print("✅ Schema initialized successfully")
            print()

            # Step 2: Generate catalog (suppliers, products, categories)
            if verbose:
                print("📦 Step 2: Generating product catalog...")
            catalog_gen = CatalogGenerator(self.db)
            catalog_stats = catalog_gen.generate_catalog(target_suppliers, target_products)
            stats['results']['catalog'] = catalog_stats
            if verbose:
                print(f"✅ Catalog generated: {catalog_stats['suppliers']} suppliers, {catalog_stats['products']} products, {catalog_stats['product_suppliers']} relationships")
            print()

            # Step 3: Generate customers
            if verbose:
                print("👥 Step 3: Generating customers...")
            customer_gen = CustomerGenerator(self.db)
            customer_ids = customer_gen.generate_customers(target_customers)
            stats['results']['customers'] = {'count': len(customer_ids)}
            if verbose:
                print(f"✅ Customers generated: {len(customer_ids)}")
            print()

            # Step 4: Generate initial inventory
            if verbose:
                print("📊 Step 4: Generating initial inventory...")
            inventory_gen = InventoryGenerator(self.db)
            initial_stock_stats = inventory_gen.generate_initial_stock()
            stats['results']['initial_stock'] = initial_stock_stats
            if verbose:
                print(f"✅ Initial stock generated: {initial_stock_stats['stock_records']} stock records, {initial_stock_stats['stock_movements']} movements")
            print()

            # Step 5: Generate orders with patterns
            if verbose:
                print("🛒 Step 5: Generating orders with seasonal patterns...")
            order_gen = OrderGenerator(self.db)
            order_stats = order_gen.generate_orders_for_period(
                start_date, end_date, target_orders, inject_anomalies
            )
            stats['results']['orders'] = order_stats
            if verbose:
                print(f"✅ Orders generated: {order_stats['total_orders']} orders, {order_stats['total_items']} items, {order_stats['total_payments']} payments, {order_stats['total_returns']} returns")
                print(f"   Days processed: {order_stats['days_processed']}")
                if inject_anomalies:
                    print(f"   Anomalies injected: {order_stats['anomalies_injected']}")
            print()

            # Step 6: Generate purchase orders and inventory movements
            if verbose:
                print("🏭 Step 6: Generating purchase orders and inventory movements...")
            purchase_stats = inventory_gen.generate_purchase_orders(start_date, end_date)
            stats['results']['purchase_orders'] = purchase_stats
            if verbose:
                print(f"✅ Purchase orders generated: {purchase_stats['purchase_orders']} orders, {purchase_stats['purchase_order_items']} items, {purchase_stats['goods_receipts']} receipts, {purchase_stats['stock_movements']} movements")
            print()

            # Step 7: Generate sales stock movements
            if verbose:
                print("📉 Step 7: Generating sales stock movements...")
            sales_movement_stats = inventory_gen.generate_sales_stock_movements()
            stats['results']['sales_movements'] = sales_movement_stats
            if verbose:
                print(f"✅ Sales stock movements generated: {sales_movement_stats['movements']} movements")
            print()

            # Step 8: Generate stock transfers
            if verbose:
                print("🔄 Step 8: Generating stock transfers...")
            transfer_stats = inventory_gen.generate_stock_transfers()
            stats['results']['transfers'] = transfer_stats
            if verbose:
                print(f"✅ Stock transfers generated: {transfer_stats['transfers']} movements")
            print()

            # Step 9: Generate shipments
            if verbose:
                print("🚚 Step 9: Generating shipments...")
            fulfillment_gen = FulfillmentGenerator(self.db)
            shipment_stats = fulfillment_gen.generate_shipments(start_date, end_date)
            stats['results']['shipments'] = shipment_stats
            if verbose:
                print(f"✅ Shipments generated: {shipment_stats['shipments']} total")
                print(f"   Delivered: {shipment_stats['delivered']}, In transit: {shipment_stats['in_transit']}, Pending: {shipment_stats['pending']}")
            print()

            # Step 10: Validate data
            if verbose:
                print("✅ Step 10: Validating data...")
            validation_stats = self._validate_data()
            stats['results']['validation'] = validation_stats
            if verbose:
                print(f"✅ Data validation completed")
                print(f"   Foreign key integrity: {'✅ Valid' if validation_stats['foreign_keys_valid'] else '❌ Invalid'}")
                print(f"   Table counts: {validation_stats['table_counts']}")
            print()

            # Step 11: Generate summary statistics
            if verbose:
                print("📊 Step 11: Generating summary statistics...")
            summary_stats = self._generate_summary_stats()
            stats['results']['summary'] = summary_stats
            if verbose:
                print("✅ Summary statistics generated")
                self._print_summary(summary_stats)
            print()

            # Step 12: Export data if requested
            if export_excel or export_csv or export_bi or export_summary:
                if verbose:
                    print("📤 Step 12: Exporting data...")
                export_stats = self._export_data(
                    export_excel=export_excel,
                    export_csv=export_csv,
                    export_bi=export_bi,
                    export_summary=export_summary
                )
                stats['results']['exports'] = export_stats
                if verbose:
                    print("✅ Data export completed")
                    if export_excel:
                        print(f"   Excel export: {export_stats['excel']}")
                    if export_csv:
                        print(f"   CSV export: {export_stats['csv_count']} files in {export_stats['csv_dir']}")
                    if export_bi:
                        print(f"   BI dashboard export: {export_stats['bi']}")
                    if export_summary:
                        print(f"   Summary report: {export_stats['summary']}")
                print()

            if verbose:
                print("🎉 Data generation completed successfully!")

        except Exception as e:
            if verbose:
                print(f"❌ Error during data generation: {e}")
            raise
        finally:
            self.db.close()

        return stats

    def _initialize_schema(self) -> None:
        """Initialize database schema."""
        # Check if database file exists
        db_file = Path(self.db_path)
        
        # If database exists and has tables, ask to recreate
        if db_file.exists():
            if self.db.table_exists('product'):
                print("⚠️  Database already exists with schema.")
                response = input("Do you want to recreate the database? (y/N): ")
                if response.lower() != 'y':
                    print("Using existing database.")
                    return
                else:
                    # Delete existing database
                    db_file.unlink()
                    print("Existing database deleted.")
        
        # Create new database with schema
        self.db.create_schema(self.schema_path)

    def _validate_data(self) -> dict:
        """Validate generated data.

        Returns:
            Dictionary with validation results
        """
        validation_stats = {
            'foreign_keys_valid': self.db.validate_foreign_keys(),
            'table_counts': {}
        }
        
        # Get counts for all main tables
        tables = [
            'category', 'supplier', 'product', 'product_supplier',
            'customer', 'sales_order', 'sales_order_item', 'payment',
            'shipment', 'purchase_order', 'purchase_order_item',
            'warehouse', 'goods_receipt', 'stock', 'stock_movement',
            'return_order', 'return_item'
        ]
        
        for table in tables:
            if self.db.table_exists(table):
                validation_stats['table_counts'][table] = self.db.get_table_count(table)
        
        return validation_stats

    def _generate_summary_stats(self) -> dict:
        """Generate summary statistics.

        Returns:
            Dictionary with summary statistics
        """
        summary = {}
        
        # Order statistics
        order_gen = OrderGenerator(self.db)
        summary['orders'] = order_gen.get_order_statistics()
        
        # Inventory statistics
        inventory_gen = InventoryGenerator(self.db)
        summary['inventory'] = inventory_gen.get_inventory_statistics()
        
        # Fulfillment statistics
        fulfillment_gen = FulfillmentGenerator(self.db)
        summary['fulfillment'] = fulfillment_gen.get_fulfillment_statistics()
        
        # Customer distribution
        customer_gen = CustomerGenerator(self.db)
        summary['customers'] = {
            'total': customer_gen.get_customer_count(),
            'region_distribution': customer_gen.get_region_distribution()
        }
        
        # Catalog statistics
        catalog_gen = CatalogGenerator(self.db)
        summary['catalog'] = {
            'category_stats': catalog_gen.get_category_stats()
        }
        
        return summary

    def _print_summary(self, summary: dict) -> None:
        """Print summary statistics.

        Args:
            summary: Summary statistics dictionary
        """
        print("📈 Summary Statistics:")
        print()
        
        # Orders
        if 'orders' in summary:
            orders = summary['orders']
            print(f"🛒 Orders:")
            print(f"   Total: {orders['total_orders']}")
            print(f"   Items: {orders['total_items']}")
            print(f"   Payments: {orders['total_payments']}")
            print(f"   Returns: {orders['total_returns']}")
            print(f"   Channel distribution: {orders['channel_distribution']}")
            print()
        
        # Inventory
        if 'inventory' in summary:
            inventory = summary['inventory']
            print(f"📊 Inventory:")
            print(f"   Stock records: {inventory['total_stock_records']}")
            print(f"   Stock movements: {inventory['total_stock_movements']}")
            print(f"   Purchase orders: {inventory['total_purchase_orders']}")
            print(f"   Movement distribution: {inventory['movement_distribution']}")
            print()
        
        # Fulfillment
        if 'fulfillment' in summary:
            fulfillment = summary['fulfillment']
            print(f"🚚 Fulfillment:")
            print(f"   Total shipments: {fulfillment['total_shipments']}")
            print(f"   Status distribution: {fulfillment['status_distribution']}")
            print(f"   Carrier distribution: {fulfillment['carrier_distribution']}")
            print(f"   Average delivery time: {fulfillment['average_delivery_days']} days")
            print()
        
        # Customers
        if 'customers' in summary:
            customers = summary['customers']
            print(f"👥 Customers:")
            print(f"   Total: {customers['total']}")
            print(f"   Region distribution: {customers['region_distribution']}")
            print()
        
        # Catalog
        if 'catalog' in summary:
            catalog = summary['catalog']
            print(f"📦 Catalog:")
            print(f"   Category distribution: {catalog['category_stats']}")
            print()

    def _export_data(
        self,
        export_excel: bool = False,
        export_csv: bool = False,
        export_bi: bool = False,
        export_summary: bool = False
    ) -> dict:
        """Export data to various formats.

        Args:
            export_excel: Whether to export to Excel
            export_csv: Whether to export to CSV
            export_bi: Whether to export BI dashboard data
            export_summary: Whether to export summary report

        Returns:
            Dictionary with export statistics
        """
        export_stats = {}
        exporter = DataExporter(self.db)
        
        if export_excel:
            excel_path = exporter.export_to_excel("ops_db_export.xlsx")
            export_stats['excel'] = excel_path
        
        if export_csv:
            csv_files = exporter.export_to_csv("csv_exports")
            export_stats['csv_count'] = len(csv_files)
            export_stats['csv_dir'] = "csv_exports"
        
        if export_bi:
            bi_path = exporter.export_bi_dashboard_data("bi_dashboard_data.xlsx")
            export_stats['bi'] = bi_path
        
        if export_summary:
            summary_path = exporter.export_summary_report("summary_report.xlsx")
            export_stats['summary'] = summary_path
        
        return export_stats


def parse_arguments():
    """Parse command line arguments.

    Returns:
        Parsed arguments
    """
    parser = argparse.ArgumentParser(
        description='Generate simulated Chilean business data for BI analytics',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  # Generate with default settings
  python -m ops_db.main
  
  # Generate with custom order volume
  python -m ops_db.main --orders 10000
  
  # Generate without anomalies
  python -m ops_db.main --no-anomalies
  
  # Generate with custom date range
  python -m ops_db.main --start-date 2025-01-01 --end-date 2026-12-31
  
  # Generate with custom database path
  python -m ops_db.main --db-path custom_database.sqlite
  
  # Generate and export to Excel
  python -m ops_db.main --export-excel
  
  # Generate and export to CSV
  python -m ops_db.main --export-csv
  
  # Generate and export BI dashboard data
  python -m ops_db.main --export-bi
  
  # Generate and export all formats
  python -m ops_db.main --export-all
        """
    )
    
    parser.add_argument(
        '--db-path',
        default='ops_db.sqlite',
        help='Path to SQLite database file (default: ops_db.sqlite)'
    )
    
    parser.add_argument(
        '--schema-path',
        help='Path to schema SQL file (default: ops_db/schema.sql)'
    )
    
    parser.add_argument(
        '--start-date',
        type=lambda d: datetime.strptime(d, '%Y-%m-%d'),
        help='Start date for data generation (YYYY-MM-DD format)'
    )
    
    parser.add_argument(
        '--end-date',
        type=lambda d: datetime.strptime(d, '%Y-%m-%d'),
        help='End date for data generation (YYYY-MM-DD format)'
    )
    
    parser.add_argument(
        '--orders',
        type=int,
        help='Target number of orders to generate'
    )
    
    parser.add_argument(
        '--customers',
        type=int,
        help='Target number of customers to generate'
    )
    
    parser.add_argument(
        '--products',
        type=int,
        help='Target number of products to generate'
    )
    
    parser.add_argument(
        '--suppliers',
        type=int,
        help='Target number of suppliers to generate'
    )
    
    parser.add_argument(
        '--no-anomalies',
        action='store_true',
        help='Disable anomaly injection'
    )
    
    parser.add_argument(
        '--export-excel',
        action='store_true',
        help='Export database to Excel file'
    )
    
    parser.add_argument(
        '--export-csv',
        action='store_true',
        help='Export database to CSV files'
    )
    
    parser.add_argument(
        '--export-bi',
        action='store_true',
        help='Export BI dashboard data to Excel'
    )
    
    parser.add_argument(
        '--export-summary',
        action='store_true',
        help='Export summary report to Excel'
    )
    
    parser.add_argument(
        '--export-all',
        action='store_true',
        help='Export all formats (Excel, CSV, BI, Summary)'
    )
    
    parser.add_argument(
        '--quiet',
        action='store_true',
        help='Reduce output verbosity'
    )
    
    return parser.parse_args()


def main():
    """Main entry point."""
    args = parse_arguments()
    
    try:
        orchestrator = DataGenerationOrchestrator(
            db_path=args.db_path,
            schema_path=args.schema_path
        )
        
        # Handle export-all option
        export_excel = args.export_excel or args.export_all
        export_csv = args.export_csv or args.export_all
        export_bi = args.export_bi or args.export_all
        export_summary = args.export_summary or args.export_all
        
        stats = orchestrator.generate_all(
            start_date=args.start_date,
            end_date=args.end_date,
            target_orders=args.orders,
            target_customers=args.customers,
            target_products=args.products,
            target_suppliers=args.suppliers,
            inject_anomalies=not args.no_anomalies,
            export_excel=export_excel,
            export_csv=export_csv,
            export_bi=export_bi,
            export_summary=export_summary,
            verbose=not args.quiet
        )
        
        if not args.quiet:
            print(f"💾 Database created at: {args.db_path}")
            print(f"📊 Total orders generated: {stats['results']['orders']['total_orders']}")
            print(f"👥 Total customers: {stats['results']['customers']['count']}")
            print(f"📦 Total products: {stats['results']['catalog']['products']}")
        
        return 0
        
    except KeyboardInterrupt:
        print("\n⚠️  Generation interrupted by user")
        return 1
    except Exception as e:
        print(f"❌ Error: {e}")
        return 1


if __name__ == '__main__':
    sys.exit(main())
