from src.schema import SupplierExtraction
from src.decide import normalize_supplier_output


def test_normalize_supplier_output():
    supplier = SupplierExtraction(
        tax_id="٣١٨-٤٠٢-٥٥٧",
        iban="EG81 0011 5306 2601 8159 0830 1661 3",
        contact_mobile="0100 482 3391",
    )

    result = normalize_supplier_output(supplier)

    assert result["tax_id"] == "318402557"
    assert result["iban"] == "EG810011530626018159083016613"
    assert result["contact_mobile"] == "+201004823391"