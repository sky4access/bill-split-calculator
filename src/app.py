import json
from decimal import Decimal, InvalidOperation, ROUND_HALF_UP


TWOPLACES = Decimal("0.01")


def money(value):
    return Decimal(value).quantize(TWOPLACES, rounding=ROUND_HALF_UP)


def parse_number(payload, field):
    if field not in payload:
        raise ValueError(f"{field} is required")
    try:
        return Decimal(str(payload[field]))
    except (InvalidOperation, TypeError, ValueError) as exc:
        raise ValueError(f"{field} must be a number") from exc


def calculate_split(bill, tip_percent, people):
    if bill <= 0:
        raise ValueError("bill must be greater than 0")
    if tip_percent < 0 or tip_percent > 100:
        raise ValueError("tipPercent must be between 0 and 100")
    if people != people.to_integral_value() or people < 1:
        raise ValueError("people must be an integer of 1 or more")

    people_count = int(people)
    tip_amount = money(bill * tip_percent / Decimal("100"))
    total = money(bill + tip_amount)
    per_person = money(total / Decimal(people_count))

    return {
        "bill": float(money(bill)),
        "tipPercent": float(tip_percent),
        "people": people_count,
        "tipAmount": float(tip_amount),
        "total": float(total),
        "perPerson": float(per_person),
    }


def response(status_code, body):
    return {
        "statusCode": status_code,
        "headers": {
            "Content-Type": "application/json",
            "Access-Control-Allow-Origin": "*",
            "Access-Control-Allow-Headers": "content-type",
            "Access-Control-Allow-Methods": "POST,OPTIONS",
        },
        "body": json.dumps(body),
    }


def parse_body(event):
    body = event.get("body")
    if body in (None, ""):
        raise ValueError("request body is required")
    if event.get("isBase64Encoded"):
        raise ValueError("base64 request bodies are not supported")
    if isinstance(body, dict):
        return body
    try:
        payload = json.loads(body)
    except json.JSONDecodeError as exc:
        raise ValueError("request body must be valid JSON") from exc
    if not isinstance(payload, dict):
        raise ValueError("request body must be a JSON object")
    return payload


def lambda_handler(event, _context):
    method = (
        event.get("requestContext", {})
        .get("http", {})
        .get("method", event.get("httpMethod", "POST"))
    )
    if method == "OPTIONS":
        return response(204, {})

    try:
        payload = parse_body(event)
        result = calculate_split(
            parse_number(payload, "bill"),
            parse_number(payload, "tipPercent"),
            parse_number(payload, "people"),
        )
        return response(200, result)
    except ValueError as exc:
        return response(400, {"error": str(exc)})
