# BookNest AWS Deployment Guide

This guide explains how to run the demo and connect it to AWS services. AWS Academy resources may be temporary and lab permissions can restrict some actions. For a public production launch, use your own AWS account, configure billing alerts, and apply the security controls listed below.

## 1. Test the local demo
1. Extract the project ZIP.
2. Open `frontend/index.html` in a browser.
3. Test search, category filtering, sorting, and the cart. The sample catalog runs locally; AWS services are not connected yet.

## 2. Create the database
1. If your lab permits it, create a MySQL database using Amazon RDS. Otherwise, use a separate `bookstore_db` database on the lab's existing MySQL EC2 instance.
2. Execute `sql/schema.sql` with a MySQL client.
3. For RDS, keep the database private. Allow inbound port `3306` only from the Lambda security group.
4. Do not hard-code database passwords in source code. Use AWS Systems Manager Parameter Store `SecureString` or AWS Secrets Manager.

## 3. Package the Lambda functions
The database-connected handlers require the `PyMySQL` dependency. Example commands for a compatible Python environment:

```bash
mkdir package
python -m pip install PyMySQL -t package/
cp backend/getBooks.py package/lambda_function.py
cd package && zip -r ../getBooks.zip . && cd ..
```

Create separate deployment packages for `createBookOrder` and `dailyBookSalesReport` as needed. Confirm that all dependencies are compatible with the selected Lambda Python runtime. Upload each package in the AWS Lambda console.

## 4. Configure Lambda and networking
- Set `DB_HOST`, `DB_NAME=bookstore_db`, `DB_USER`, and `DB_PASSWORD` as environment variables for the demo. For production, retrieve secrets from a secret store instead of exposing credentials in plain environment variables.
- If RDS is in private subnets, configure Lambda VPC access, subnet routing, and security groups accordingly.
- Give each Lambda role only the permissions it needs. The functions need CloudWatch Logs permissions; the report function also needs permission to publish to its specific SNS topic; secret-reading permissions should be limited to the relevant secret.
- Verify timeout, memory, VPC routing, DNS, and security-group rules.

## 5. Configure API Gateway
Create an HTTP API and integrate these routes with Lambda:
- `GET /books` → `getBooks`
- `GET /books/{id}` → `getBooks`
- `POST /orders` → `createBookOrder`

Configure CORS to allow only your frontend origin. Set `API_BASE_URL` in `frontend/app.js` to your API Gateway invoke URL, then upload the updated frontend files again.

## 6. Host the frontend on S3
For a lab demo, upload the files inside `frontend/` to an S3 bucket if the lab policy permits it. Check the lab's access restrictions before enabling website hosting. For production, keep the S3 bucket private and use CloudFront with HTTPS and an optional custom domain. Do not make the bucket public unless you have a deliberate, reviewed reason.

## 7. Configure SNS and EventBridge sales reports
1. Create an SNS Standard topic and add an email subscription. Open the confirmation email and confirm the subscription.
2. Set `SNS_TOPIC_ARN` on the `dailyBookSalesReport` Lambda. Give its execution role `sns:Publish` permission only for that topic.
3. Create an EventBridge schedule and select the report Lambda as the target. Example: 8:00 PM UTC Monday through Saturday uses `cron(0 20 ? * MON-SAT *)`. This is 1:30 AM India Standard Time on the following day. Convert the time carefully if you want the report at 8:00 PM IST.
4. Review execution details and errors in CloudWatch Logs.

## 8. Before launching to real customers
- Integrate a payment provider and verify payment webhooks server-side.
- Implement customer and administrator authentication and authorization.
- Implement shipping, cancellations, refunds, and inventory reconciliation.
- Add input validation, throttling, backups, monitoring, and HTTPS.
- Configure billing alerts and least-privilege IAM roles.

**Important:** `createBookOrder` creates a demo order only; it does not collect or verify payment. Do not expose it as a real checkout endpoint until secure authentication, payment processing, and order reconciliation are implemented.
