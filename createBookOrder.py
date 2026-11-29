"""Starter AWS Lambda handler: POST /orders.
Accepts {"items":[{"book_id":1,"quantity":2}, ...]}.
No payment processing is implemented. Add customer identity, shipping validation,
rate limiting, and a verified payment-provider webhook before production use.
"""
import json
import os
import pymysql
from pymysql.cursors import DictCursor

HEADERS = {"Content-Type": "application/json", "Access-Control-Allow-Origin": os.getenv("ALLOWED_ORIGIN", "*"), "Access-Control-Allow-Headers": "Content-Type,Authorization", "Access-Control-Allow-Methods": "POST,OPTIONS"}

def get_connection():
    return pymysql.connect(host=os.environ["DB_HOST"], user=os.environ["DB_USER"], password=os.environ["DB_PASSWORD"], database=os.getenv("DB_NAME", "bookstore_db"), connect_timeout=5, cursorclass=DictCursor, autocommit=False)

def response(code, payload):
    return {"statusCode": code, "headers": HEADERS, "body": json.dumps(payload, default=str)}

def lambda_handler(event, context):
    if event.get("httpMethod") == "OPTIONS": return {"statusCode": 204, "headers": HEADERS, "body": ""}
    try:
        payload = json.loads(event.get("body") or "{}")
        items = payload.get("items")
        if not isinstance(items, list) or not items or len(items) > 50:
            return response(400, {"message": "Provide 1 to 50 items"})
        normalized = {}
        for item in items:
            book_id, qty = int(item["book_id"]), int(item["quantity"])
            if book_id <= 0 or qty <= 0 or qty > 20: return response(400, {"message": "Invalid book ID or quantity"})
            normalized[book_id] = normalized.get(book_id, 0) + qty
        conn = get_connection()
        try:
            with conn.cursor() as cur:
                total = 0
                for book_id, qty in normalized.items():
                    cur.execute("SELECT id,price,stock_quantity FROM books WHERE id=%s AND is_active=1 FOR UPDATE", (book_id,))
                    book = cur.fetchone()
                    if not book: raise ValueError("One or more books are unavailable")
                    if book["stock_quantity"] < qty: raise ValueError("Insufficient stock for one or more books")
                    total += float(book["price"]) * qty
                cur.execute("INSERT INTO orders (order_status,subtotal,currency) VALUES ('PENDING',%s,'INR')", (round(total, 2),))
                order_id = cur.lastrowid
                for book_id, qty in normalized.items():
                    cur.execute("SELECT price FROM books WHERE id=%s", (book_id,))
                    price = cur.fetchone()["price"]
                    cur.execute("INSERT INTO order_items (order_id,book_id,quantity,unit_price) VALUES (%s,%s,%s,%s)", (order_id, book_id, qty, price))
                    cur.execute("UPDATE books SET stock_quantity=stock_quantity-%s WHERE id=%s", (qty, book_id))
            conn.commit()
            return response(201, {"message": "Demo order created; payment not collected", "order_id": order_id, "subtotal": round(total, 2), "currency": "INR", "status": "PENDING"})
        except ValueError as exc:
            conn.rollback(); return response(400, {"message": str(exc)})
        except Exception:
            conn.rollback(); raise
        finally:
            conn.close()
    except (KeyError, TypeError, ValueError, json.JSONDecodeError) as exc:
        return response(400, {"message": "Invalid order payload"})
    except Exception:
        print("Order creation failed; inspect CloudWatch logs for details.")
        return response(500, {"message": "Unable to create order right now"})
