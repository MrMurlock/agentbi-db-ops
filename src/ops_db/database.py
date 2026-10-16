"""Database manager for SQLite operations."""

import sqlite3
import contextlib
from pathlib import Path
from typing import Any, Optional, List, Dict, Tuple
from datetime import datetime


class DatabaseManager:
    """Manages SQLite database connections and operations."""

    def __init__(self, db_path: str = "ops_db.sqlite"):
        """Initialize database manager.

        Args:
            db_path: Path to SQLite database file
        """
        self.db_path = Path(db_path)
        self.connection: Optional[sqlite3.Connection] = None

    def connect(self) -> sqlite3.Connection:
        """Establish database connection.

        Returns:
            SQLite connection object
        """
        if self.connection is None:
            self.connection = sqlite3.connect(
                self.db_path,
                detect_types=sqlite3.PARSE_DECLTYPES | sqlite3.PARSE_COLNAMES
            )
            self.connection.row_factory = sqlite3.Row
            # Enable foreign keys
            self.connection.execute("PRAGMA foreign_keys = ON")
            # Enable WAL mode for better concurrency
            self.connection.execute("PRAGMA journal_mode = WAL")
        return self.connection

    def close(self) -> None:
        """Close database connection."""
        if self.connection is not None:
            self.connection.close()
            self.connection = None

    @contextlib.contextmanager
    def transaction(self):
        """Context manager for transactions."""
        conn = self.connect()
        try:
            yield conn
            conn.commit()
        except Exception:
            conn.rollback()
            raise

    def create_schema(self, schema_path: str) -> None:
        """Create database schema from SQL file.

        Args:
            schema_path: Path to SQL schema file
        """
        schema_file = Path(schema_path)
        if not schema_file.exists():
            raise FileNotFoundError(f"Schema file not found: {schema_path}")

        with self.transaction() as conn:
            with open(schema_file, 'r', encoding='utf-8') as f:
                schema_sql = f.read()
                conn.executescript(schema_sql)

    def execute_query(
        self,
        query: str,
        params: Optional[Tuple[Any, ...]] = None,
        fetch: bool = False
    ) -> Optional[List[sqlite3.Row]]:
        """Execute a SQL query.

        Args:
            query: SQL query string
            params: Query parameters
            fetch: Whether to fetch and return results

        Returns:
            Query results if fetch=True, None otherwise
        """
        conn = self.connect()
        cursor = conn.cursor()
        
        if params:
            cursor.execute(query, params)
        else:
            cursor.execute(query)

        if fetch:
            return cursor.fetchall()
        return None

    def execute_batch_insert(
        self,
        table: str,
        columns: List[str],
        data: List[Dict[str, Any]],
        batch_size: int = 1000
    ) -> int:
        """Batch insert data into a table.

        Args:
            table: Table name
            columns: List of column names
            data: List of dictionaries with column values
            batch_size: Number of rows to insert per batch

        Returns:
            Number of rows inserted
        """
        if not data:
            return 0

        conn = self.connect()
        cursor = conn.cursor()

        placeholders = ', '.join(['?' for _ in columns])
        columns_str = ', '.join(columns)
        query = f"INSERT INTO {table} ({columns_str}) VALUES ({placeholders})"

        total_inserted = 0
        
        with self.transaction() as conn:
            for i in range(0, len(data), batch_size):
                batch = data[i:i + batch_size]
                values = [
                    tuple(row.get(col) for col in columns)
                    for row in batch
                ]
                cursor.executemany(query, values)
                total_inserted += len(batch)

        return total_inserted

    def get_table_count(self, table: str) -> int:
        """Get row count for a table.

        Args:
            table: Table name

        Returns:
            Number of rows in table
        """
        result = self.execute_query(f"SELECT COUNT(*) as count FROM {table}", fetch=True)
        return result[0]['count'] if result else 0

    def table_exists(self, table: str) -> bool:
        """Check if a table exists.

        Args:
            table: Table name

        Returns:
            True if table exists, False otherwise
        """
        result = self.execute_query(
            "SELECT name FROM sqlite_master WHERE type='table' AND name=?",
            (table,),
            fetch=True
        )
        return len(result) > 0

    def get_last_insert_id(self) -> int:
        """Get the last inserted row ID.

        Returns:
            Last insert row ID
        """
        conn = self.connect()
        cursor = conn.cursor()
        cursor.execute("SELECT last_insert_rowid()")
        return cursor.fetchone()[0]

    def validate_foreign_keys(self) -> bool:
        """Validate foreign key constraints.

        Returns:
            True if all foreign keys are valid, False otherwise
        """
        conn = self.connect()
        try:
            result = conn.execute("PRAGMA foreign_key_check").fetchall()
            return len(result) == 0
        except sqlite3.Error:
            return False

    def update_timestamp(self, table: str, record_id: int, timestamp_col: str = 'updated_at') -> None:
        """Update timestamp column for a record.

        Args:
            table: Table name
            record_id: Record ID
            timestamp_col: Timestamp column name
        """
        timestamp = datetime.now().isoformat()
        self.execute_query(
            f"UPDATE {table} SET {timestamp_col} = ? WHERE id = ?",
            (timestamp, record_id)
        )
        self.connect().commit()

    def apply_stock_movement(self, product_id: int, warehouse_id: int, quantity: float) -> None:
        """Apply stock movement to stock table.

        Args:
            product_id: Product ID
            warehouse_id: Warehouse ID
            quantity: Quantity change (positive for increase, negative for decrease)
        """
        timestamp = datetime.now().isoformat()
        
        # Check if stock record exists
        result = self.execute_query(
            "SELECT quantity_on_hand FROM stock WHERE product_id = ? AND warehouse_id = ?",
            (product_id, warehouse_id),
            fetch=True
        )

        if result:
            # Update existing record
            new_quantity = result[0]['quantity_on_hand'] + quantity
            if new_quantity < 0:
                raise ValueError(f"Stock cannot be negative. Current: {result[0]['quantity_on_hand']}, Change: {quantity}")
            
            self.execute_query(
                """UPDATE stock 
                   SET quantity_on_hand = ?, updated_at = ? 
                   WHERE product_id = ? AND warehouse_id = ?""",
                (new_quantity, timestamp, product_id, warehouse_id)
            )
        else:
            # Insert new record
            if quantity < 0:
                raise ValueError(f"Cannot create stock record with negative quantity: {quantity}")
            
            self.execute_query(
                """INSERT INTO stock (product_id, warehouse_id, quantity_on_hand, quantity_reserved, updated_at)
                   VALUES (?, ?, ?, 0, ?)""",
                (product_id, warehouse_id, quantity, timestamp)
            )
        
        self.connect().commit()

    def __enter__(self):
        """Context manager entry."""
        self.connect()
        return self

    def __exit__(self, exc_type, exc_val, exc_tb):
        """Context manager exit."""
        self.close()
