
import unittest
from types import SimpleNamespace
from unittest.mock import patch

from google.genai.errors import APIError
from src.llm_client import generate_response


class TestRetries(unittest.TestCase):

    def setUp(self):
        # Simulate a successful Gemini response.
        self.fake_response = SimpleNamespace(
            text="Supplier information extracted.",
            usage_metadata=SimpleNamespace(
                prompt_token_count=20,
                candidates_token_count=15,
                thoughts_token_count=0,
            ),
        )

    def test_two_failures_then_success(self):
        # Simulate two 503 errors, followed by success.
        error_503 = APIError(
            code=503,
            response_json={
                "error": {"message": "Service unavailable"}
            },
        )

        with patch(
            "src.llm_client.client.models.generate_content"
        ) as mock_generate, patch(
            "src.llm_client.time.sleep"
        ) as mock_sleep, patch(
            "src.llm_client.wait_for_rate_limit"
        ), patch(
            "src.llm_client.log_llm_call"
        ):

            mock_generate.side_effect = [
                error_503,
                error_503,
                self.fake_response,
            ]

            text, usage, cost = generate_response(
                "Extract supplier details"
            )

            self.assertEqual(
                text, "Supplier information extracted."
            )
            self.assertEqual(usage["input_tokens"], 20)
            self.assertEqual(usage["output_tokens"], 15)

            # Exactly three API attempts.
            self.assertEqual(mock_generate.call_count, 3)

            # Retry delays: 2 and 4 seconds.
            self.assertEqual(
                [call.args[0] for call in mock_sleep.call_args_list],
                [2, 4],
            )

    def test_429_then_success(self):
        # Simulate a rate-limit error, followed by success.
        error_429 = APIError(
            code=429,
            response_json={
                "error": {"message": "Rate limit exceeded"}
            },
        )

        with patch(
            "src.llm_client.client.models.generate_content"
        ) as mock_generate, patch(
            "src.llm_client.time.sleep"
        ) as mock_sleep, patch(
            "src.llm_client.wait_for_rate_limit"
        ), patch(
            "src.llm_client.log_llm_call"
        ):

            mock_generate.side_effect = [
                error_429,
                self.fake_response,
            ]

            text, usage, cost = generate_response("Test prompt")

            self.assertEqual(text, "Supplier information extracted.")
            self.assertEqual(mock_generate.call_count, 2)

            # One retry delay.
            self.assertEqual(
                [call.args[0] for call in mock_sleep.call_args_list],
                [2],
            )

    def test_400_does_not_retry(self):
        # A bad request should not be retried.
        error_400 = APIError(
            code=400,
            response_json={
                "error": {"message": "Invalid request"}
            },
        )

        with patch(
            "src.llm_client.client.models.generate_content"
        ) as mock_generate, patch(
            "src.llm_client.time.sleep"
        ) as mock_sleep, patch(
            "src.llm_client.wait_for_rate_limit"
        ), patch(
            "src.llm_client.log_llm_call"
        ):

            mock_generate.side_effect = error_400

            with self.assertRaises(APIError):
                generate_response("Invalid prompt")

            # Only one API attempt.
            self.assertEqual(mock_generate.call_count, 1)

            # No retry delay.
            mock_sleep.assert_not_called()


if __name__ == "__main__":
    unittest.main()
