from src.validators import validate_tax_id
from src.lookup_tool import normalize_tax_id
from src.validators import (
    validate_required_fields,
    validate_tax_id,
    validate_cr_number,
    validate_cr_office,
    validate_iban,
    validate_bank_name,
    validate_mobile,
    validate_email,
    is_free_email_domain,
    validate_category,
    validate_conflicts,
)
from src.validators import (
    normalize_text,
    normalize_iban,
)
from datetime import datetime

import json
from pathlib import Path
def evaluate_vendor_matches(tax_id: str, vendor_matches: list):
    """Classify vendor matches according to R9."""

    rejections = []
    warnings = []
    matches = []

    normalized_tax_id = normalize_tax_id(tax_id)

    for vendor in vendor_matches:
        vendor_tax_id = normalize_tax_id(vendor["tax_id"])
        same_tax_id = normalized_tax_id == vendor_tax_id

        matched_by = vendor["matched_by"]
        status = vendor["status"].strip().lower()

        # R9a, R9b, R9c: Same tax ID
        if "tax_id" in matched_by:
            if status == "active":
                rule = "R9a"
                code = "DUPLICATE_TAX_ID"
                rejections.append(code)

            elif status == "inactive":
                rule = "R9b"
                code = "REACTIVATE_EXISTING"
                rejections.append(code)

            elif status == "blocked":
                rule = "R9c"
                code = "VENDOR_BLOCKED"
                rejections.append(code)

            else:
                rule = None

            if rule:
                matches.append({
                    "rule": rule,
                    "vendor_id": vendor["vendor_id"],
                    "status": status,
                })

        # R9d: Same IBAN, different tax ID
        if "iban" in matched_by and not same_tax_id:
            rejections.append("DUPLICATE_IBAN")

            matches.append({
                "rule": "R9d",
                "vendor_id": vendor["vendor_id"],
                "status": status,
            })

        # R9e: Similar name, different tax ID
        if "name" in matched_by and not same_tax_id:
            warnings.append("POSSIBLE_DUPLICATE_NAME")

            matches.append({
                "rule": "R9e",
                "vendor_id": vendor["vendor_id"],
                "status": status,
            })

    return rejections, warnings, matches



def check_batch_duplicate(tax_id: str, approved_registrations: dict):
    """Check whether this tax ID was approved earlier in the batch."""

    normalized_tax_id = normalize_tax_id(tax_id)

    previous_registration_id = approved_registrations.get(
        normalized_tax_id
    )

    if previous_registration_id:
        return {
            "code": "DUPLICATE_IN_BATCH",
            "match": {
                "rule": "R10",
                "registration_id": previous_registration_id,
            },
        }

    return None


def record_approved_registration(
    tax_id: str,
    registration_id: str,
    approved_registrations: dict
):
    """Record an approved registration for future duplicate checks."""

    normalized_tax_id = normalize_tax_id(tax_id)

    approved_registrations[normalized_tax_id] = registration_id



def check_suspicious_instructions(suspicious_instructions: list):
    """Check whether the supplier document contains suspicious instructions."""

    if suspicious_instructions:
        return ["SUSPICIOUS_INSTRUCTION"]

    return []

def evaluate_field_rules(supplier):
    """Evaluate supplier information against rules R1-R8."""

    rejections = []
    warnings = []

    # R1: Check required fields
    missing_fields = validate_required_fields(supplier)

    for field in missing_fields:
        rejections.append(f"MISSING_FIELD:{field}")

    # R2: Validate Tax ID
    if supplier.tax_id and not validate_tax_id(supplier.tax_id):
        rejections.append("TAX_ID_INVALID")

    # R3: Validate commercial registration
    if supplier.cr_number and not validate_cr_number(supplier.cr_number):
        rejections.append("CR_INVALID")

    if supplier.cr_office and not validate_cr_office(supplier.cr_office):
        rejections.append("CR_INVALID")

    # R4: Validate IBAN
    iban_is_valid = (
        bool(supplier.iban)
        and validate_iban(supplier.iban)
    )

    if supplier.iban and not iban_is_valid:
        rejections.append("IBAN_INVALID")

    # R5: Validate bank name only if IBAN is valid
    if iban_is_valid and supplier.bank_name:
        if not validate_bank_name(supplier.bank_name, supplier.iban):
            rejections.append("BANK_NAME_MISMATCH")

    # R6a: Validate mobile
    if supplier.contact_mobile and not validate_mobile(supplier.contact_mobile):
        rejections.append("MOBILE_INVALID")

    # R6b: Validate email format
    email_is_valid = (
        bool(supplier.contact_email)
        and validate_email(supplier.contact_email)
    )

    if supplier.contact_email and not email_is_valid:
        rejections.append("EMAIL_INVALID")

    # R6c: Check free email domain
    if email_is_valid and is_free_email_domain(supplier.contact_email):
        warnings.append("FREE_EMAIL_DOMAIN")

    # R7: Validate category
    if supplier.category and not validate_category(supplier.category):
        rejections.append("OUT_OF_SCOPE_CATEGORY")

    # R8: Check unresolved conflicts
    if not validate_conflicts(supplier.conflicts):
        for conflict in supplier.conflicts:
            rejections.append(
                f"INCONSISTENT_DATA:{conflict.field}"
            )

    return rejections, warnings

def evaluate_supplier(
    supplier,
    vendor_matches: list,
    approved_registrations: dict
):
    """Combine R1-R11 and make the final decision in code."""

    # R1-R8: Field validation
    rejections, warnings = evaluate_field_rules(supplier)

    # R9: Existing vendor matches
    vendor_rejections, vendor_warnings, matches = (
        evaluate_vendor_matches(
            supplier.tax_id or "",
            vendor_matches
        )
    )

    rejections.extend(vendor_rejections)
    warnings.extend(vendor_warnings)

    # R10: Duplicate registrations in the current batch
    if supplier.tax_id and validate_tax_id(supplier.tax_id):
        batch_result = check_batch_duplicate(
            supplier.tax_id,
            approved_registrations
        )

        if batch_result:
            rejections.append(batch_result["code"])
            matches.append(batch_result["match"])

    # R11: Suspicious instructions
    warnings.extend(
        check_suspicious_instructions(
            supplier.suspicious_instructions
        )
    )

    # Remove duplicate reason codes without losing their order
    rejections = list(dict.fromkeys(rejections))
    warnings = list(dict.fromkeys(warnings))

    # Final decision
    decision = "rejected" if rejections else "approved"

    return {
        "decision": decision,
        "reasons": rejections,
        "warnings": warnings,
        "matches": matches,
    }
def normalize_supplier_output(supplier):
    """Return supplier data with normalized output values."""

    supplier_data = supplier.model_dump()

    # Normalize Tax ID
    if supplier_data["tax_id"]:
        supplier_data["tax_id"] = normalize_text(
            supplier_data["tax_id"]
        )

    # Normalize IBAN
    if supplier_data["iban"]:
        supplier_data["iban"] = normalize_iban(
            supplier_data["iban"]
        )

    # Normalize mobile number
    if supplier_data["contact_mobile"]:
        mobile = normalize_text(
            supplier_data["contact_mobile"]
        )

        if mobile.startswith("0020"):
            mobile = mobile[4:]

        elif mobile.startswith("+20"):
            mobile = mobile[3:]

        elif mobile.startswith("0"):
            mobile = mobile[1:]

        supplier_data["contact_mobile"] = "+20" + mobile

    return supplier_data
def build_output_record(
    registration_id: str,
    source_file: str,
    supplier,
    decision_result: dict,
    prompt_version: str,
    model: str,
):
    """Build the final JSON record for a supplier registration."""

    supplier_data = normalize_supplier_output(supplier)

    return {
        "registration_id": registration_id,
        "source_file": source_file,
        "decision": decision_result["decision"],
        "reasons": decision_result["reasons"],
        "warnings": decision_result["warnings"],
        "matches": decision_result["matches"],
        "supplier": supplier_data,
        "prompt_version": prompt_version,
        "model": model,
        "processed_at": datetime.now().astimezone().isoformat(
            timespec="seconds"
        ),
    }

def save_output_record(record: dict, output_dir="out"):
    """Save a registration record in its decision folder."""

    decision = record["decision"]

    output_folder = Path(output_dir) / decision
    output_folder.mkdir(parents=True, exist_ok=True)

    output_path = (
        output_folder
        / f"{record['registration_id']}.json"
    )

    with output_path.open("w", encoding="utf-8") as file:
        json.dump(
            record,
            file,
            ensure_ascii=False,
            indent=2
        )

    return output_path