import json
import sys
import unittest
from decimal import Decimal
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from src.app import calculate_split, lambda_handler, parse_number


class CalculateSplitTests(unittest.TestCase):
    def test_example_bill(self):
        result = calculate_split(Decimal("86.40"), Decimal("18"), Decimal("3"))
        self.assertEqual(result["tipAmount"], 15.55)
        self.assertEqual(result["total"], 101.95)
        self.assertEqual(result["perPerson"], 33.98)

    def test_zero_tip(self):
        result = calculate_split(Decimal("20"), Decimal("0"), Decimal("2"))
        self.assertEqual(result["tipAmount"], 0.0)
        self.assertEqual(result["total"], 20.0)
        self.assertEqual(result["perPerson"], 10.0)

    def test_rejects_invalid_people(self):
        with self.assertRaisesRegex(ValueError, "people must be an integer"):
            calculate_split(Decimal("10"), Decimal("10"), Decimal("1.5"))

    def test_rejects_missing_field(self):
        with self.assertRaisesRegex(ValueError, "bill is required"):
            parse_number({}, "bill")


class HandlerTests(unittest.TestCase):
    def test_success(self):
        event = {
            "requestContext": {"http": {"method": "POST"}},
            "body": json.dumps({"bill": 86.40, "tipPercent": 18, "people": 3}),
        }
        result = lambda_handler(event, None)
        body = json.loads(result["body"])
        self.assertEqual(result["statusCode"], 200)
        self.assertEqual(body["perPerson"], 33.98)

    def test_validation_error(self):
        event = {
            "requestContext": {"http": {"method": "POST"}},
            "body": json.dumps({"bill": 86.40, "tipPercent": 18, "people": 0}),
        }
        result = lambda_handler(event, None)
        body = json.loads(result["body"])
        self.assertEqual(result["statusCode"], 400)
        self.assertIn("people", body["error"])


if __name__ == "__main__":
    unittest.main()
