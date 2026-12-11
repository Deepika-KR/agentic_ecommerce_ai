"""MySQL connection and database helper functions."""
import os
from decimal import Decimal
import mysql.connector
from mysql.connector import Error
from dotenv import load_dotenv

load_dotenv()


def get_connection():
    """Open a new MySQL connection using .env configuration."""
    return mysql.connector.connect(
        host=os.getenv("MYSQL_HOST", "localhost"),
        port=int(os.getenv("MYSQL_PORT", "3306")),
        user=os.getenv("MYSQL_USER", "root"),
        password=os.getenv("MYSQL_PASSWORD", ""),
        database=os.getenv("MYSQL_DATABASE", "ecommerce_db"),
        autocommit=False,
    )


def initialize_database():
    """Create the required table and add demo products if missing."""
    # The database itself must already exist; run schema.sql once first.
    conn = get_connection()
    try:
        cur = conn.cursor()
        cur.execute("""
            CREATE TABLE IF NOT EXISTS ecommerce (
                id INT AUTO_INCREMENT PRIMARY KEY,
                record_type ENUM('product', 'order') NOT NULL,
                customer_name VARCHAR(120) NULL,
                product_name VARCHAR(160) NOT NULL,
                quantity INT NOT NULL DEFAULT 1,
                unit_price DECIMAL(10,2) NOT NULL DEFAULT 0.00,
                status ENUM('available', 'placed', 'cancelled') NOT NULL DEFAULT 'available',
                created_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP
            )
        """)
        products = [
            ("Wireless Mouse", 50, Decimal("799.00")),
            ("Mechanical Keyboard", 25, Decimal("2499.00")),
            ("USB-C Hub", 30, Decimal("1599.00")),
            ("Laptop Stand", 20, Decimal("1199.00")),
        ]
        for name, stock, price in products:
            cur.execute(
                "SELECT id FROM ecommerce WHERE record_type='product' AND product_name=%s LIMIT 1",
                (name,),
            )
            if cur.fetchone() is None:
                cur.execute(
                    """INSERT INTO ecommerce
                       (record_type, product_name, quantity, unit_price, status)
                       VALUES ('product', %s, %s, %s, 'available')""",
                    (name, stock, price),
                )
        conn.commit()
        cur.close()
    except Exception:
        conn.rollback()
        raise
    finally:
        conn.close()


def get_products():
    conn = get_connection()
    try:
        cur = conn.cursor(dictionary=True)
        cur.execute("""
            SELECT id, product_name, quantity AS stock, unit_price, status
            FROM ecommerce
            WHERE record_type='product' AND status='available'
            ORDER BY product_name
        """)
        rows = cur.fetchall()
        for row in rows:
            row["unit_price"] = float(row["unit_price"])
        return rows
    finally:
        conn.close()


def get_orders(customer_name=None):
    conn = get_connection()
    try:
        cur = conn.cursor(dictionary=True)
        if customer_name:
            cur.execute("""
                SELECT id AS order_id, customer_name, product_name, quantity,
                       unit_price, status, created_at
                FROM ecommerce
                WHERE record_type='order' AND customer_name=%s
                ORDER BY id DESC
            """, (customer_name,))
        else:
            cur.execute("""
                SELECT id AS order_id, customer_name, product_name, quantity,
                       unit_price, status, created_at
                FROM ecommerce
                WHERE record_type='order'
                ORDER BY id DESC
                LIMIT 100
            """)
        rows = cur.fetchall()
        for row in rows:
            row["unit_price"] = float(row["unit_price"])
            row["created_at"] = str(row["created_at"])
        return rows
    finally:
        conn.close()
