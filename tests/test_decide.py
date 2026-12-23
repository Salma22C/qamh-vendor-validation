
from src.decide import evaluate_vendor_matches


def test_active_vendor_same_tax_id():
    vendor_matches = [{
        "vendor_id": "V-10001",
        "legal_name": "Saad Plastics",
        "tax_id": "712331211",
        "status": "active",
        "matched_by": ["tax_id"],
    }]

    rejections, warnings, matches = evaluate_vendor_matches(
        "712331211",
        vendor_matches
    )

    assert "DUPLICATE_TAX_ID" in rejections
    assert warnings == []
    assert matches[0]["rule"] == "R9a"


def test_duplicate_iban_different_tax_id():
    vendor_matches = [{
        "vendor_id": "V-10002",
        "legal_name": "Another Supplier",
        "tax_id": "123456789",
        "status": "active",
        "matched_by": ["iban"],
    }]

    rejections, warnings, matches = evaluate_vendor_matches(
        "987654321",
        vendor_matches
    )

    assert "DUPLICATE_IBAN" in rejections
    assert warnings == []
    assert matches[0]["rule"] == "R9d"


def test_possible_duplicate_name():
    vendor_matches = [{
        "vendor_id": "V-10003",
        "legal_name": "Saad Plastics",
        "tax_id": "123456789",
        "status": "active",
        "matched_by": ["name"],
    }]

    rejections, warnings, matches = evaluate_vendor_matches(
        "987654321",
        vendor_matches
    )

    assert rejections == []
    assert "POSSIBLE_DUPLICATE_NAME" in warnings
    assert matches[0]["rule"] == "R9e"


def test_inactive_vendor_same_tax_id():
    vendor_matches = [{
        "vendor_id": "V-10004",
        "legal_name": "Old Supplier",
        "tax_id": "712331211",
        "status": "inactive",
        "matched_by": ["tax_id"],
    }]

    rejections, warnings, matches = evaluate_vendor_matches(
        "712331211",
        vendor_matches
    )

    assert "REACTIVATE_EXISTING" in rejections
    assert warnings == []
    assert matches[0]["rule"] == "R9b"


def test_blocked_vendor_same_tax_id():
    vendor_matches = [{
        "vendor_id": "V-10005",
        "legal_name": "Blocked Supplier",
        "tax_id": "712331211",
        "status": "blocked",
        "matched_by": ["tax_id"],
    }]

    rejections, warnings, matches = evaluate_vendor_matches(
        "712331211",
        vendor_matches
    )

    assert "VENDOR_BLOCKED" in rejections
    assert warnings == []
    assert matches[0]["rule"] == "R9c"