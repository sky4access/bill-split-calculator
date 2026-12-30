# Bill Split Calculator — Design

Status: draft  
Date: 2026-12-30  
Region: `us-east-1`  
AWS account: `557690608868`

## Why this project

This is a small proof of concept for a browser page, an AWS Lambda calculation, and a code-based deploy.

A bill-split calculator is a good first project because:

- The page only needs a few inputs and a result.
- The Lambda work is real math, with validation and rounding.
- Success is easy to check by hand.
- The same shape can later support other calculators.

## Goal

A user opens a simple web page, enters a bill, tip percent, and number of people, then sees the tip, total, and amount each person owes.

The browser does not do the official calculation. It sends the inputs to a Lambda function and displays the returned result.

## User flow

1. Open the web page.
2. Enter:
   - Bill amount, for example `86.40`
   - Tip percent, for example `18`
   - Number of people, for example `3`
3. Click **Calculate**.
4. The page calls the API.
5. Lambda validates the input, calculates the split, and returns JSON.
6. The page shows:
   - Tip amount
   - Total with tip
   - Amount per person

Example:

| Input | Value |
| --- | --- |
| Bill | `86.40` |
| Tip | `18%` |
| People | `3` |

| Result | Value |
| --- | --- |
| Tip amount | `15.55` |
| Total | `101.95` |
| Each person | `33.98` |

The last person may be one cent off if the total does not divide evenly. The first version can show the rounded per-person amount and note that rounding is to the nearest cent.

## Calculation

```text
tip_amount = round(bill * tip_percent / 100, 2)
total = round(bill + tip_amount, 2)
per_person = round(total / people, 2)
```

Validation rules:

- `bill` must be a number greater than `0`
- `tip_percent` must be a number from `0` to `100`
- `people` must be an integer of `1` or more
- Reject missing or non-numeric values with HTTP `400`

## Architecture

```text
Browser
  |
  |  GET /
  v
S3 static website  ---- HTML / CSS / JS
  |
  |  POST /split
  v
API Gateway HTTP API
  |
  v
Lambda function  ---- Python
  |
  v
CloudWatch Logs
```

The page is static. API Gateway is the public HTTP front door for Lambda. Lambda owns validation and math.

## AWS resources

| Resource | Purpose |
| --- | --- |
| S3 bucket | Host the static web page |
| S3 public read policy or CloudFront | Let the browser load the page |
| API Gateway HTTP API | Receive `POST /split` from the page |
| Lambda function | Validate input and calculate the split |
| IAM role for Lambda | Allow Lambda to write logs |
| CloudWatch log group | Store Lambda logs |
| Lambda permission | Allow API Gateway to invoke the function |

Optional later:

| Resource | Purpose |
| --- | --- |
| CloudFront | HTTPS and a single public URL for the page |
| Custom domain | Friendly hostname |
| GitHub Actions | Deploy on push |

For the first version, S3 website hosting plus API Gateway is enough. CloudFront can wait.

CORS must allow the S3 page origin to call the API.

## API

`POST /split`

Request:

```json
{
  "bill": 86.40,
  "tipPercent": 18,
  "people": 3
}
```

Success `200`:

```json
{
  "bill": 86.40,
  "tipPercent": 18,
  "people": 3,
  "tipAmount": 15.55,
  "total": 101.95,
  "perPerson": 33.98
}
```

Error `400`:

```json
{
  "error": "people must be an integer of 1 or more"
}
```

## Deploy with code

This Mac currently has AWS CLI, Python, and `boto3`. It does not yet have Node.js, AWS SAM CLI, CDK, or Terraform.

Recommended deploy path: **AWS SAM**.

SAM is a good fit because the project is Lambda plus API Gateway plus a small static site, and the infrastructure stays in one template.

Planned repo layout:

```text
bill-split-calculator/
  DESIGN.md
  README.md
  template.yaml          # SAM / CloudFormation
  samconfig.toml
  src/app.py             # Lambda handler
  web/index.html
  web/app.js
  web/styles.css
  tests/test_app.py
```

Deploy commands after SAM CLI is installed:

```bash
sam build
sam deploy --guided
```

Later deploys:

```bash
sam build && sam deploy
```

SAM will create or update the CloudFormation stack. Destroy with:

```bash
sam delete
```

Alternative if we want to stay Python-only: a CloudFormation template plus a small `boto3` deploy script. SAM is still the cleaner first choice.

## Local checks before deploy

- Unit-test the calculation and validation in `tests/test_app.py`
- Open `web/index.html` locally only for layout; the real calculation still goes through the API after deploy
- After deploy, open the S3 website URL and run the example bill above

## Out of scope for v1

- User accounts
- Saving past bills
- Database
- Payments
- Mobile app
- Custom domain

## Implementation order

1. Create the Lambda calculation and unit tests.
2. Add the SAM template for Lambda, API Gateway, IAM, and logs.
3. Build the static page and point it at the API URL.
4. Add the S3 website resources to the same stack.
5. Install SAM CLI, deploy to `us-east-1`, and verify the example calculation in the browser.
6. Record the live URLs and teardown steps in `README.md`.

## Open choices

These can stay as written unless you want a different calculator or deploy tool:

- Calculator: bill split with tip
- Runtime: Python 3.13 or the newest Lambda Python runtime available at deploy time
- Frontend hosting: S3 website for v1
- Infrastructure as code: AWS SAM
