import json

from src.schema import SupplierExtraction
from src.decide import (
    evaluate_supplier,
    build_output_record,
    save_output_record,
)


def test_build_and_save_output_record(tmp_path):
    supplier = SupplierExtraction(
        legal_name="Example Foods",
        tax_id="318-402-557",
        cr_number="48213",
        cr_office="Cairo",
        category="raw_materials",
        city="Cairo",
        governorate="Cairo",
        contact_name="Sara Example",
        contact_mobile="0100 482 3391",
        contact_email="sara@company.com",
        bank_name="Delta Commercial Bank",
        iban="EG81 0011 5306 2601 8159 0830 1661 3",
    )

    decision_result = evaluate_supplier(
        supplier=supplier,
        vendor_matches=[],
        approved_registrations={}
    )

    record = build_output_record(
        registration_id="REG-TEST",
        source_file="REG-TEST.txt",
        supplier=supplier,
        decision_result=decision_result,
        prompt_version="extract_v1",
        model="test-model",
    )

    output_path = save_output_record(
        record,
        output_dir=str(tmp_path)
    )

    assert output_path.exists()
    assert output_path.parent.name == "approved"

    saved_record = json.loads(
        output_path.read_text(encoding="utf-8")
    )

    assert saved_record["registration_id"] == "REG-TEST"
    assert saved_record["decision"] == "approved"
    assert saved_record["supplier"]["tax_id"] == "318402557"
    assert saved_record["supplier"]["contact_mobile"] == "+201004823391"