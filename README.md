# Bill Split Calculator

Proof of concept: a web page sends bill details to AWS Lambda and shows the split.

See [DESIGN.md](DESIGN.md) for the architecture and API contract.

## What it does

1. Open the page.
2. Enter bill amount, tip percent, and number of people.
3. The page calls `POST /split`.
4. Lambda validates the input and returns tip, total, and amount per person.

Example: `$86.40`, `18%` tip, `3` people → `$15.55` tip, `$101.95` total, `$33.98` each.

## Prerequisites

- AWS CLI signed in (`aws sts get-caller-identity`)
- Python 3
- AWS SAM CLI (`sam --version`)

This Mac already has those tools. Default region is `us-east-1`.

## Run locally

From the project folder:

```bash
python3 -m unittest tests.test_app
python3 scripts/local_server.py
```

Open [http://127.0.0.1:8000](http://127.0.0.1:8000).

The local server serves the page and handles `POST /split` with the same calculation code as Lambda.

## Deploy

From the project folder:

```bash
./scripts/deploy.sh
```

That script:

1. Runs the unit tests
2. Builds and deploys the SAM stack `bill-split-calculator`
3. Writes the live API URL into `web/config.js`
4. Uploads the static page to the S3 website bucket
5. Prints the API URL and website URL

Equivalent manual steps:

```bash
python3 -m unittest tests.test_app
sam build
sam deploy
```

Then copy the `ApiUrl` output into `web/config.js`:

```js
window.BILL_SPLIT_API_BASE_URL = "https://YOUR_API_ID.execute-api.us-east-1.amazonaws.com";
```

Upload the page:

```bash
aws s3 sync web/ s3://YOUR_BUCKET_NAME/ --delete
```

Open the `WebsiteUrl` output in a browser and run the example calculation.

Current deploy from 2026-12-30:

- API: `https://ynfmfujp9i.execute-api.us-east-1.amazonaws.com`
- Website: `http://bill-split-calculator-557690608868-us-east-1.s3-website-us-east-1.amazonaws.com`

## Useful AWS checks

```bash
aws cloudformation describe-stacks --stack-name bill-split-calculator --query "Stacks[0].Outputs"
curl -X POST "$API_URL/split" \
  -H "Content-Type: application/json" \
  -d '{"bill":86.40,"tipPercent":18,"people":3}'
```

## Tear down

```bash
aws s3 rm "s3://bill-split-calculator-557690608868-us-east-1" --recursive
sam delete --stack-name bill-split-calculator --region us-east-1
```

Empty the website bucket before deleting the stack if CloudFormation cannot remove a non-empty bucket.

## Project layout

```text
src/app.py              Lambda handler and calculation
tests/test_app.py       Unit tests
web/                    Static page
template.yaml           SAM / CloudFormation resources
samconfig.toml          Default SAM deploy settings
scripts/local_server.py Local page + API
scripts/deploy.sh       Test, deploy, and publish the page
```
