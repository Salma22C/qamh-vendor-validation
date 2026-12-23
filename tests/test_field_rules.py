from src.schema import SupplierExtraction
from src.decide import evaluate_field_rules


def test_invalid_tax_id():
    supplier = SupplierExtraction(
        legal_name="Test Company",
        tax_id="123",
    )

    rejections, warnings = evaluate_field_rules(supplier)

    assert "TAX_ID_INVALID" in rejections


def test_free_email_warning():
    supplier = SupplierExtraction(
        legal_name="Test Company",
        contact_email="supplier@gmail.com",
    )

    rejections, warnings = evaluate_field_rules(supplier)

    assert "FREE_EMAIL_DOMAIN" in warnings

def test_invalid_iban_skips_bank_name_check():
    supplier = SupplierExtraction(
        legal_name="Test Company",
        iban="INVALID",
        bank_name="Wrong Bank",
    )

    rejections, warnings = evaluate_field_rules(supplier)

    assert "IBAN_INVALID" in rejections
    assert "BANK_NAME_MISMATCH" not in rejections