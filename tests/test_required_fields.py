from src.schema import SupplierExtraction
from src.validators import validate_required_fields


def test_missing_required_fields():
    supplier = SupplierExtraction(
        legal_name="Test Company",
        tax_id=None,
        iban=None
    )

    missing = validate_required_fields(supplier)

    assert "tax_id" in missing
    assert "iban" in missing
    assert len(missing) == 11