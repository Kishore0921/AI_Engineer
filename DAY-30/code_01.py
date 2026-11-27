# Prerequisites & Setup
# pip install requests
import unittest
from unittest.mock import patch, MagicMock
import requests


# --- Sample Application Code to Test ---
def calculate_discount(price: float, discount_percent: float) -> float:
    if price < 0:
        raise ValueError("Price cannot be negative.")
    if not (0 <= discount_percent <= 100):
        raise ValueError("Discount must be between 0 and 100.")
    return round(price * (1 - discount_percent / 100), 2)


def fetch_user_profile(user_id: int) -> dict:
    response = requests.get(f"https://example.com{user_id}", timeout=5)
    response.raise_for_status()
    return response.json()


# --- Automated Test Suite ---
class TestProjectFunctions(unittest.TestCase):
    # 1. Test expected inputs
    def test_calculate_discount_valid(self):
        self.assertEqual(calculate_discount(100.0, 20.0), 80.0)
        self.assertEqual(calculate_discount(49.99, 0.0), 49.99)

    # 2. Test unexpected / invalid inputs
    def test_calculate_discount_invalid_inputs(self):
        with self.assertRaises(ValueError):
            calculate_discount(-50.0, 10.0)  # Negative price
        with self.assertRaises(ValueError):
            calculate_discount(100.0, 150.0)  # Discount > 100%

    # 3. Test API responses (mocked for deterministic execution)
    @patch("requests.get")
    def test_fetch_user_profile_success(self, mock_get):
        mock_response = MagicMock()
        mock_response.status_code = 200
        mock_response.json.return_value = {"id": 1, "name": "Aarav"}
        mock_get.return_value = mock_response

        result = fetch_user_profile(1)
        self.assertEqual(result["name"], "Aarav")

    @patch("requests.get")
    def test_fetch_user_profile_failure(self, mock_get):
        mock_response = MagicMock()
        mock_response.raise_for_status.side_effect = requests.HTTPError("404 Not Found")
        mock_get.return_value = mock_response

        with self.assertRaises(requests.HTTPError):
            fetch_user_profile(999)


def run_test_report():
    loader = unittest.TestLoader()
    suite = loader.loadTestsFromTestCase(TestProjectFunctions)

    # Run tests with verbosity=2 to show each test name and PASS/FAIL status
    runner = unittest.TextTestRunner(verbosity=2)
    result = runner.run(suite)

    print("\n" + "=" * 45)
    print("AUTOMATED TEST SUMMARY REPORT")
    print("=" * 45)
    print(f"Total Tests Run : {result.testsRun}")
    print(f"Passed          : {result.testsRun - len(result.failures) - len(result.errors)}")
    print(f"Failed          : {len(result.failures)}")
    print(f"Errors          : {len(result.errors)}")
    print("=" * 45)


if __name__ == "__main__":
    run_test_report()
