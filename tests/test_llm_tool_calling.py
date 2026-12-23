
from types import SimpleNamespace
from unittest.mock import patch

from src.llm_client import lookup_vendor_with_gemini
import pytest

def test_gemini_requests_vendor_lookup_then_returns_matches():

    # 1. Simulate Gemini requesting the lookup_vendor tool.
    function_call = SimpleNamespace(
        name="lookup_vendor",
        args={
            "tax_id": "712331211",
            "iban": "EG050011778570428830502944939",
            "name": "Saad Plastics S.A.E.",
        },
    )

    first_response = SimpleNamespace(
        candidates=[
            SimpleNamespace(
                content=SimpleNamespace(
                    parts=[
                        SimpleNamespace(function_call=function_call)
                    ]
                )
            )
        ]
    )

    # 2. Simulate Gemini's final response after receiving lookup results.
    second_response = SimpleNamespace(
        candidates=[
            SimpleNamespace(
                content=SimpleNamespace(
                    parts=[
                        SimpleNamespace(function_call=None)
                    ]
                )
            )
        ]
    )

    # 3. Simulate the Python lookup result.
    fake_matches = [
        {
            "vendor_id": "V-10001",
            "legal_name": "Saad Plastics S.A.E.",
            "status": "active",
            "matched_by": ["tax_id"],
        }
    ]

    usage_1 = {
        "input_tokens": 100,
        "output_tokens": 30,
        "thinking_tokens": 5,
    }

    usage_2 = {
        "input_tokens": 120,
        "output_tokens": 20,
        "thinking_tokens": 0,
    }

    cost_1 = {"cost_usd": 0.001, "cost_egp": 0.05}
    cost_2 = {"cost_usd": 0.002, "cost_egp": 0.10}

    with patch(
        "src.llm_client.call_gemini_with_retry"
    ) as mock_gemini, patch(
        "src.llm_client.lookup_vendor"
    ) as mock_lookup:

        mock_gemini.side_effect = [
            (first_response, usage_1, cost_1),
            (second_response, usage_2, cost_2),
        ]

        mock_lookup.return_value = fake_matches

        # 4. Run the function-calling workflow.
        matches, total_usage, total_cost, tool_requests = (
            lookup_vendor_with_gemini(
                supplier=SimpleNamespace(
                    model_dump_json=lambda **kwargs: '{"name": "Saad Plastics"}'
                ),
                registration_id="TEST-001",
            )
        )

    # 5. Verify Python executed the lookup with Gemini's arguments.
    mock_lookup.assert_called_once_with(
        tax_id="712331211",
        iban="EG050011778570428830502944939",
        name="Saad Plastics S.A.E.",
    )

    # 6. Verify Gemini was called twice.
    assert mock_gemini.call_count == 2

    # 7. Verify the lookup matches were returned.
    assert matches == fake_matches

    # 8. Verify usage was aggregated across both Gemini calls.
    assert total_usage == {
        "input_tokens": 220,
        "output_tokens": 50,
        "thinking_tokens": 5,
    }

    # 9. Verify costs were aggregated.
    assert total_cost["cost_usd"] == pytest.approx(0.003)
    assert total_cost["cost_egp"] == pytest.approx(0.15)

    # 10. Verify Python executed one tool request.
    assert tool_requests == 1
