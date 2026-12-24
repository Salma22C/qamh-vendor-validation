
import csv
import json
from pathlib import Path

from src.extractor import (
    extract_supplier_information,
    PROMPT_VERSION,
)
from src.decide import (
    evaluate_supplier,
    build_output_record,
    save_output_record,
    record_approved_registration,
)
from src.llm_client import (
    MODEL,
    lookup_vendor_with_gemini,
    get_api_request_count,
)


# Project paths
PROJECT_ROOT = Path(__file__).resolve().parent
REGISTRATIONS_DIR = PROJECT_ROOT / "data" / "registrations"
OUTPUT_DIR = PROJECT_ROOT / "out_final"


# Files are processed in filename order, as required by R10.
SUMMARY_FIELDS = [
    "registration_id",
    "source_file",
    "decision",
    "reasons",
    "warnings",
    "matches",
    "requests",
    "input_tokens",
    "output_tokens",
    "thinking_tokens",
    "est_cost_usd",
    "est_cost_egp",
]


def read_registration(file_path: Path) -> str:
    """Read a registration document as text."""
    return file_path.read_text(encoding="utf-8")


def save_error(
    registration_id: str,
    file_path: Path,
    error: Exception,
):
    """Save a failed registration without stopping the batch."""

    error_dir = OUTPUT_DIR / "errors"
    error_dir.mkdir(parents=True, exist_ok=True)

    error_record = {
        "registration_id": registration_id,
        "source_file": file_path.name,
        "status": "error",
        "error": str(error),
    }

    error_path = error_dir / f"{registration_id}.json"

    error_path.write_text(
        json.dumps(error_record, ensure_ascii=False, indent=2),
        encoding="utf-8",
    )


def write_run_summary(rows: list):
    """Write the CSV summary for the entire run."""

    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    summary_path = OUTPUT_DIR / "run_summary.csv"

    with summary_path.open(
        "w",
        encoding="utf-8",
        newline="",
    ) as file:
        writer = csv.DictWriter(
            file,
            fieldnames=SUMMARY_FIELDS,
        )
        writer.writeheader()
        writer.writerows(rows)


def main():
    error_dir = OUTPUT_DIR / "errors"
    error_dir.mkdir(parents=True, exist_ok=True)

    # Preserve previous error records.
    # Count only errors from the current run.

    registration_files = sorted(
        file_path
        for file_path in REGISTRATIONS_DIR.iterdir()
        if file_path.is_file()
        and file_path.suffix.lower() in {".txt", ".json"}
    )

    # Track tax IDs approved earlier in this batch (R10).
    approved_registrations = {}

    summary_rows = []
    errors_this_run = 0

    for file_path in registration_files:
        registration_id = file_path.stem

        print(f"\nProcessing {registration_id}...")

        # Record API attempts before processing this registration.
        api_requests_before = get_api_request_count()

        try:
            # 1. Read registration
            document_text = read_registration(file_path)

            # 2. Extract structured supplier information
            supplier, extraction_usage, extraction_cost = (
                extract_supplier_information(
                    document_text=document_text,
                    registration_id=registration_id,
                )
            )

            # 3. Look up existing vendors through Gemini function calling.
            vendor_matches, tool_usage, tool_cost, _ = (
                lookup_vendor_with_gemini(
                    supplier=supplier,
                    registration_id=registration_id,
                )
            )

            # 4. Make the decision in Python, never in Gemini.
            decision_result = evaluate_supplier(
                supplier=supplier,
                vendor_matches=vendor_matches,
                approved_registrations=approved_registrations,
            )

            # 5. Build and save the output record.
            output_record = build_output_record(
                registration_id=registration_id,
                source_file=file_path.name,
                supplier=supplier,
                decision_result=decision_result,
                prompt_version=PROMPT_VERSION,
                model=MODEL,
            )

            save_output_record(
                output_record,
                output_dir=OUTPUT_DIR,
            )

            # Only approved registrations enter the batch tracker.
            if decision_result["decision"] == "approved":
                record_approved_registration(
                    supplier.tax_id,
                    registration_id,
                    approved_registrations,
                )

            # 6. Aggregate usage from extraction and tool calls.
            input_tokens = (
                extraction_usage["input_tokens"]
                + tool_usage["input_tokens"]
            )

            output_tokens = (
                extraction_usage["output_tokens"]
                + tool_usage["output_tokens"]
            )

            thinking_tokens = (
                extraction_usage["thinking_tokens"]
                + tool_usage["thinking_tokens"]
            )

            total_cost_usd = (
                extraction_cost["cost_usd"]
                + tool_cost["cost_usd"]
            )

            total_cost_egp = (
                extraction_cost["cost_egp"]
                + tool_cost["cost_egp"]
            )

            # 7. Add the registration to the run summary.
            summary_rows.append({
                "registration_id": registration_id,
                "source_file": file_path.name,
                "decision": decision_result["decision"],
                "reasons": "|".join(decision_result["reasons"]),
                "warnings": "|".join(decision_result["warnings"]),
                "matches": json.dumps(decision_result["matches"]),
                "requests": (
                    get_api_request_count() - api_requests_before
                ),
                "input_tokens": input_tokens,
                "output_tokens": output_tokens,
                "thinking_tokens": thinking_tokens,
                "est_cost_usd": total_cost_usd,
                "est_cost_egp": total_cost_egp,
            })

            print(f"Decision: {decision_result['decision']}")

        except Exception as error:
            print(f"Error processing {registration_id}: {error}")
            save_error(registration_id, file_path, error)
            errors_this_run += 1

    # 8. Save the batch summary.
    write_run_summary(summary_rows)

    print("\nProcessing finished.")
    print(f"Successfully processed: {len(summary_rows)}")
    print(f"Errors: {errors_this_run}")
    print(f"Total API attempts: {get_api_request_count()}")

if __name__ == "__main__":
    main()
