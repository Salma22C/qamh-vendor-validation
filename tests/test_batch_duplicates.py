
from src.decide import (
    check_batch_duplicate,
    record_approved_registration,
)


def test_duplicate_in_batch():
    approved_registrations = {}

    record_approved_registration(
        "318-402-557",
        "REG-001",
        approved_registrations
    )

    result = check_batch_duplicate(
        "318402557",
        approved_registrations
    )

    assert result["code"] == "DUPLICATE_IN_BATCH"
    assert result["match"]["rule"] == "R10"
    assert result["match"]["registration_id"] == "REG-001"


def test_new_tax_id_is_not_duplicate():
    approved_registrations = {
        "318402557": "REG-001"
    }

    result = check_batch_duplicate(
        "712331211",
        approved_registrations
    )

    assert result is None

