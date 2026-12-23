import csv
from pathlib import Path
from src.validators import normalize_text
import re
from difflib import SequenceMatcher


VENDOR_MASTER_PATH = (
    Path(__file__).resolve().parent.parent
    / "data"
    / "vendor_master.csv"
)

REMOVED_NAME_WORDS = {
    "llc",
    "co",
    "company",
    "trading",
    "for",
    "el",
    "al",
    "and",
}

def load_vendor_master():
    """Load vendor records from the CSV file."""

    with VENDOR_MASTER_PATH.open(
        mode="r",
        encoding="utf-8",
        newline=""
    ) as file:
        reader = csv.DictReader(file)
        return list(reader)

def normalize_tax_id(tax_id: str) -> str:
    """Remove spaces and dashes and convert Arabic digits."""

    return normalize_text(tax_id)


def normalize_lookup_iban(iban: str) -> str:
    """Remove spaces and convert IBAN to uppercase."""

    return iban.replace(" ", "").upper()


def normalize_vendor_name(name: str) -> str:
    """Normalize a vendor name for comparison."""

    name = name.lower()

    # Remove S.A.E. and SAE
    name = re.sub(r"\bs\s*\.?\s*a\s*\.?\s*e\.?\b", " ", name)

    # Replace punctuation with spaces
    name = re.sub(r"[^a-z0-9\s]", " ", name)

    # Split into individual words
    words = name.split()

    # Remove business words
    words = [
        word for word in words
        if word not in REMOVED_NAME_WORDS
    ]

    return " ".join(words)

def names_match(name1: str, name2: str) -> bool:
    normalized_name1 = normalize_vendor_name(name1)
    normalized_name2 = normalize_vendor_name(name2)

    similarity = SequenceMatcher(
        None,
        normalized_name1,
        normalized_name2
    ).ratio()

    return normalized_name1 == normalized_name2 or similarity >= 0.90


def lookup_vendor(tax_id: str, iban: str, name: str):
    """Find all matching vendors in the vendor master."""

    vendors = load_vendor_master()
    matches = []

    # Normalize the incoming supplier information
    normalized_tax_id = normalize_tax_id(tax_id or "")
    normalized_iban = normalize_lookup_iban(iban or "")

    # Check every existing vendor
    for vendor in vendors:
        vendor_tax_id = normalize_tax_id(vendor["tax_id"])
        vendor_iban = normalize_lookup_iban(vendor["iban"])

        # Compare the supplier with the current vendor
        tax_id_match = bool(normalized_tax_id) and (
            normalized_tax_id == vendor_tax_id
        )

        iban_match = bool(normalized_iban) and (
            normalized_iban == vendor_iban
        )

        name_match = bool(name and name.strip()) and names_match(
            name, vendor["legal_name"]
        )

        # Record the matching reasons
        matched_by = []

        if tax_id_match:
            matched_by.append("tax_id")

        if iban_match:
            matched_by.append("iban")

        if name_match:
            matched_by.append("name")

        # Collect the vendor if at least one condition matches
        if matched_by:
            matches.append({
                "vendor_id": vendor["vendor_id"],
                "legal_name": vendor["legal_name"],
                "tax_id": vendor["tax_id"],
                "status": vendor["status"],
                "matched_by": matched_by,
            })

    return matches
