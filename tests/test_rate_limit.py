
import unittest
from unittest.mock import patch

import src.llm_client as llm_client


class TestRateLimit(unittest.TestCase):

    def setUp(self):
        # Reset the previous request time before each test
        llm_client.last_request_time = None

    def test_rate_limit_waits_when_needed(self):

        with patch(
            "src.llm_client.time.monotonic",
            side_effect=[100, 100, 103, 105]
        ), patch(
            "src.llm_client.time.sleep"
        ) as mock_sleep:

            # First request: no previous request
            llm_client.wait_for_rate_limit()

            # Second request: only 3 seconds have passed
            llm_client.wait_for_rate_limit()

            # We should wait for the remaining 2 seconds
            mock_sleep.assert_called_once_with(2)


if __name__ == "__main__":
    unittest.main()
