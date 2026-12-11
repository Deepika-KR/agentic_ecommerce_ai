"""LangChain tools that perform real ecommerce operations in MySQL."""
from decimal import Decimal
from langchain_core.tools import tool
from db import get_connection, get_products, get_orders


@tool
def search_products(search_term: str = "") -> dict:
    """Find available products and their current price and stock. Use this before placing an order."""
    products = get_products()
    term = (search_term or "").strip().lower()
    if term:
        products = [p for p in products if term in p["product_name"].lower()]
    return {"products": products, "count": len(products)}


@tool
def create_order(customer_name: str, product_name: str, quantity: int) -> dict:
    """Create a new customer order. Call only when the user clearly asks to place/buy/order a product and provides customer name, product, and quantity."""
    customer_name = (customer_name or "").strip()
    product_name = (product_name or "").strip()
    if not customer_name:
        return {"ok": False, "message": "Customer name is required."}
    if not product_name:
        return {"ok": False, "message": "Product name is required."}
    if quantity < 1 or quantity > 100:
        return {"ok": False, "message": "Quantity must be between 1 and 100."}

    conn = get_connection()
    try:
        cur = conn.cursor(dictionary=True)
        cur.execute("""
            SELECT id, product_name, quantity, unit_price
            FROM ecommerce
            WHERE record_type='product' AND status='available'
              AND LOWER(product_name)=LOWER(%s)
            LIMIT 1 FOR UPDATE
        """, (product_name,))
        product = cur.fetchone()
        if not product:
            conn.rollback()
            return {"ok": False, "message": f"Product '{product_name}' was not found. Use search_products to see available items."}
        if product["quantity"] < quantity:
            conn.rollback()
            return {"ok": False, "message": f"Only {product['quantity']} unit(s) of {product['product_name']} are in stock."}

        cur.execute(
            """INSERT INTO ecommerce
               (record_type, customer_name, product_name, quantity, unit_price, status)
               VALUES ('order', %s, %s, %s, %s, 'placed')""",
            (customer_name, product["product_name"], quantity, product["unit_price"]),
        )
        order_id = cur.lastrowid
        cur.execute("UPDATE ecommerce SET quantity=quantity-%s WHERE id=%s", (quantity, product["id"]))
        conn.commit()
        total = Decimal(str(product["unit_price"])) * quantity
        return {
            "ok": True,
            "message": "Order placed successfully.",
            "order_id": order_id,
            "customer_name": customer_name,
            "product_name": product["product_name"],
            "quantity": quantity,
            "unit_price": float(product["unit_price"]),
            "total": float(total),
            "status": "placed",
        }
    except Exception:
        conn.rollback()
        raise
    finally:
        conn.close()


@tool
def cancel_order(order_id: int, customer_name: str) -> dict:
    """Cancel a placed order. Require the order ID and customer name; only the matching customer's order can be cancelled."""
    if order_id < 1 or not (customer_name or "").strip():
        return {"ok": False, "message": "A valid order ID and customer name are required."}
    conn = get_connection()
    try:
        cur = conn.cursor(dictionary=True)
        cur.execute("""
            SELECT id, customer_name, product_name, quantity, status
            FROM ecommerce
            WHERE id=%s AND record_type='order'
            FOR UPDATE
        """, (order_id,))
        order = cur.fetchone()
        if not order:
            conn.rollback()
            return {"ok": False, "message": f"Order #{order_id} was not found."}
        if order["customer_name"].strip().lower() != customer_name.strip().lower():
            conn.rollback()
            return {"ok": False, "message": "Customer name does not match this order. No changes were made."}
        if order["status"] != "placed":
            conn.rollback()
            return {"ok": False, "message": f"Order #{order_id} cannot be cancelled because its status is '{order['status']}'."}

        cur.execute("UPDATE ecommerce SET status='cancelled' WHERE id=%s", (order_id,))
        # Restore stock to the product record.
        cur.execute("""
            UPDATE ecommerce
            SET quantity=quantity+%s
            WHERE record_type='product' AND LOWER(product_name)=LOWER(%s)
        """, (order["quantity"], order["product_name"]))
        conn.commit()
        return {
            "ok": True,
            "message": f"Order #{order_id} cancelled successfully.",
            "order_id": order_id,
            "product_name": order["product_name"],
            "quantity": order["quantity"],
            "status": "cancelled",
        }
    except Exception:
        conn.rollback()
        raise
    finally:
        conn.close()


@tool
def lookup_orders(customer_name: str = "") -> dict:
    """Look up recent orders. If a customer name is supplied, return only that customer's orders."""
    orders = get_orders(customer_name.strip() or None)
    return {"orders": orders, "count": len(orders)}
