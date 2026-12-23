
import sys
import json
from pathlib import Path

# Add the project root to Python's import path
PROJECT_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(PROJECT_ROOT))

from src.extractor import extract_supplier_information

REGISTRATIONS_DIR = PROJECT_ROOT / "data" / "registrations"

for registration_id in ["REG-007", "REG-015"]:
    print(f"\n{'=' * 50}")
    print(f"Testing {registration_id} with extract_v2")
    print("=" * 50)

    source_file = REGISTRATIONS_DIR / f"{registration_id}.txt"
    document_text = source_file.read_text(encoding="utf-8")

    supplier, usage, cost = extract_supplier_information(
        document_text=document_text,
        registration_id=registration_id
    )

    print("\nEXTRACTED DATA:")
    print(json.dumps(
        supplier.model_dump(mode="json"),
        indent=2,
        ensure_ascii=False
    ))

    print("\nUSAGE:")
    print(usage)

    print("\nCOST:")
    print(cost)
