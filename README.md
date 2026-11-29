# BookNest — AWS Serverless Bookstore Starter

A starter e-commerce bookstore project inspired by the AWS Academy Lambda sales-report lab. It contains a responsive storefront, MySQL schema/sample data, Lambda handlers, and deployment notes.

## What's included

- `frontend/` — responsive HTML/CSS/JavaScript catalog, search/filter/sort, cart drawer, demo checkout.
- `sql/schema.sql` — MySQL database and tables: books, customers, orders, order_items; sample catalog.
- `backend/getBooks.py` — Lambda handler for `GET /books` and `GET /books/{id}`.
- `backend/createBookOrder.py` — Lambda handler for `POST /orders`; validates quantities, locks stock rows and creates a demo order transactionally.
- `backend/dailyBookSalesReport.py` — scheduled report Lambda that publishes daily totals to SNS.
- `docs/AWS_DEPLOYMENT_GUIDE.md` — beginner-friendly AWS deployment walkthrough.

## Run the frontend locally

Open `frontend/index.html` in a browser. The sample catalog/cart work without AWS. Cart contents are stored in browser local storage. Checkout intentionally does not collect payment details.

## Connect to AWS

1. Create a MySQL database and run `sql/schema.sql`.
2. Package `pymysql` with each database-connected Lambda (or attach a compatible Lambda layer).
3. Set `DB_HOST`, `DB_NAME=bookstore_db`, `DB_USER`, `DB_PASSWORD`; for production, prefer Secrets Manager or SSM Parameter Store with least-privilege IAM.
4. Deploy `getBooks.py` as `getBooks`, `createBookOrder.py` as `createBookOrder`, and `dailyBookSalesReport.py` as `dailyBookSalesReport`.
5. Create API Gateway routes: `GET /books`, `GET /books/{id}`, `POST /orders`; enable appropriate CORS and throttling.
6. Set `frontend/app.js` `API_BASE_URL` to your API Gateway invoke URL.
7. Upload the frontend to S3 for a lab demo. For a public production website, prefer private S3 + CloudFront + HTTPS/custom domain rather than a public S3 website endpoint.
8. Create an SNS topic, subscribe and confirm your email, then set `SNS_TOPIC_ARN` on the report Lambda. Add an EventBridge schedule.

## Important limitations before real launch

This is a learning scaffold, not a production-ready commerce system. It has no payment gateway, customer authentication, shipping/address workflow, refunds, admin interface, tax calculation, or order-confirmation/payment reconciliation. The demo order endpoint must not be exposed publicly as a real checkout until those controls are implemented. Configure an exact allowed frontend origin instead of `*`, restrict database access to the Lambda security group, keep the DB private, use TLS, add authentication/rate limits/WAF as appropriate, and configure billing alerts. Never commit credentials or access keys.

## Suggested AWS architecture

Browser → CloudFront/private S3 frontend → API Gateway → Lambda → private MySQL database. `dailyBookSalesReport` is invoked by EventBridge and emails a summary via SNS. Lambda logs go to CloudWatch Logs; DB credentials should be retrieved securely from SSM Parameter Store or Secrets Manager.
