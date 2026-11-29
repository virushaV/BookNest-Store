"""Scheduled AWS Lambda starter: daily sales report -> SNS email.
Configure DB_* environment variables and SNS_TOPIC_ARN. EventBridge can trigger this daily.
"""
import json, os
from datetime import datetime, timezone
import boto3, pymysql
from pymysql.cursors import DictCursor

def lambda_handler(event, context):
    conn = pymysql.connect(host=os.environ["DB_HOST"], user=os.environ["DB_USER"], password=os.environ["DB_PASSWORD"], database=os.getenv("DB_NAME", "bookstore_db"), connect_timeout=5, cursorclass=DictCursor, autocommit=True)
    try:
        with conn.cursor() as cur:
            cur.execute("SELECT COUNT(*) AS order_count, COALESCE(SUM(subtotal),0) AS revenue FROM orders WHERE order_status IN ('CONFIRMED','FULFILLED') AND created_at >= UTC_DATE() AND created_at < UTC_DATE() + INTERVAL 1 DAY")
            totals = cur.fetchone()
            cur.execute("SELECT b.title, SUM(oi.quantity) AS units_sold FROM order_items oi JOIN orders o ON o.id=oi.order_id JOIN books b ON b.id=oi.book_id WHERE o.order_status IN ('CONFIRMED','FULFILLED') AND o.created_at >= UTC_DATE() AND o.created_at < UTC_DATE() + INTERVAL 1 DAY GROUP BY b.id,b.title ORDER BY units_sold DESC LIMIT 5")
            top_books = cur.fetchall()
        report = f"BookNest daily sales report (UTC date: {datetime.now(timezone.utc).date()})\nOrders: {totals['order_count']}\nRevenue: INR {float(totals['revenue']):.2f}\nTop books:\n"
        report += "\n".join(f"- {b['title']}: {b['units_sold']} units" for b in top_books) if top_books else "No confirmed sales today."
        boto3.client("sns").publish(TopicArn=os.environ["SNS_TOPIC_ARN"], Subject="BookNest Daily Sales Report", Message=report)
        return {"statusCode": 200, "body": json.dumps({"message": "Report sent"})}
    finally:
        conn.close()
