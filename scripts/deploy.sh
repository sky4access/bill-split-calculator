#!/usr/bin/env bash
set -euo pipefail

ROOT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
STACK_NAME="${STACK_NAME:-bill-split-calculator}"
REGION="${AWS_REGION:-us-east-1}"

cd "$ROOT_DIR"

python3 -m unittest tests.test_app

sam build
sam deploy --stack-name "$STACK_NAME" --region "$REGION"

API_URL="$(aws cloudformation describe-stacks \
  --stack-name "$STACK_NAME" \
  --region "$REGION" \
  --query "Stacks[0].Outputs[?OutputKey=='ApiUrl'].OutputValue" \
  --output text)"
BUCKET_NAME="$(aws cloudformation describe-stacks \
  --stack-name "$STACK_NAME" \
  --region "$REGION" \
  --query "Stacks[0].Outputs[?OutputKey=='WebsiteBucketName'].OutputValue" \
  --output text)"
WEBSITE_URL="$(aws cloudformation describe-stacks \
  --stack-name "$STACK_NAME" \
  --region "$REGION" \
  --query "Stacks[0].Outputs[?OutputKey=='WebsiteUrl'].OutputValue" \
  --output text)"

cat > "$ROOT_DIR/web/config.js" <<EOF
window.BILL_SPLIT_API_BASE_URL = "${API_URL}";
EOF

aws s3 sync "$ROOT_DIR/web/" "s3://${BUCKET_NAME}/" --region "$REGION" --delete

echo
echo "API URL: ${API_URL}"
echo "Website: ${WEBSITE_URL}"
