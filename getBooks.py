"""AWS Lambda handler: GET /books and GET /books/{id}.
Requires PyMySQL in the deployment package or a Lambda layer.
Environment variables: DB_HOST, DB_NAME, DB_USER, DB_PASSWORD.
For production, load DB credentials from AWS Secrets Manager or SSM Parameter Store.
"""
import json
import os
import pymysql
from pymysql.cursors import DictCursor

HEADERS = {
    "Content-Type": "application/json",
    "Access-Control-Allow-Origin": os.getenv("ALLOWED_ORIGIN", "*"),  # restrict in production
    "Access-Control-Allow-Headers": "Content-Type,Authorization",
    "Access-Control-Allow-Methods": "GET,OPTIONS",
}

def get_connection():
    return pymysql.connect(
        host=os.environ["DB_HOST"], user=os.environ["DB_USER"],
        password=os.environ["DB_PASSWORD"], database=os.getenv("DB_NAME", "bookstore_db"),
        connect_timeout=5, cursorclass=DictCursor, autocommit=True,
    )

def lambda_handler(event, context):
    if event.get("httpMethod") == "OPTIONS":
        return {"statusCode": 204, "headers": HEADERS, "body": ""}
    book_id = (event.get("pathParameters") or {}).get("id")
    try:
        with get_connection() as conn, conn.cursor() as cur:
            if book_id:
                cur.execute("SELECT id,title,author,category,description,price,stock_quantity FROM books WHERE id=%s AND is_active=1", (book_id,))
                row = cur.fetchone()
                if not row:
                    return {"statusCode": 404, "headers": HEADERS, "body": json.dumps({"message": "Book not found"})}
                rows = row
            else:
                cur.execute("SELECT id,title,author,category,description,price,stock_quantity FROM books WHERE is_active=1 ORDER BY id")
                rows = cur.fetchall()
        return {"statusCode": 200, "headers": HEADERS, "body": json.dumps(rows, default=str)}
    except Exception:
        # Do not expose DB errors or credentials to clients.
        print("Database request failed; inspect the associated CloudWatch log for the trace.")
        return {"statusCode": 500, "headers": HEADERS, "body": json.dumps({"message": "Unable to load books right now"})}
