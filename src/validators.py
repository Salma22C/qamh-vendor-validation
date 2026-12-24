from src.schema import FieldConflict

ALLOWED_CR_OFFICES = {
    "Cairo",
    "Giza",
    "Alexandria",
    "10th of Ramadan",
    "6th of October",
    "Obour",
    "Sadat City",
    "Badr City",
    "Mansoura",
    "Tanta",
    "Zagazig",
    "Ismailia",
    "Port Said",
    "Suez",
    "Damietta",
    "Fayoum",
    "Beni Suef",
    "Minya",
    "Assiut",
    "Sohag",
    "Kafr El Sheikh",
}
# Index	Character
# 0–1	EG
# 2–3	81 (check digits)
# 4–7	0011 (bank code)
# 8–11	5306 (branch code)
BANK_CODES = {
    "0011": "Delta Commercial Bank",
    "0023": "Nile Capital Bank",
    "0037": "Cairo Trade Bank",
    "0042": "Suez Union Bank",
    "0056": "Alexandria Gulf Bank",
    "0068": "Misr Heritage Bank",
}
FREE_EMAIL_DOMAINS = {
    "gmail.com",
    "yahoo.com",
    "hotmail.com",
    "outlook.com",
}
VALID_CATEGORIES = {
    "raw_materials",
    "packaging",
}

REQUIRED_FIELDS = [
    "legal_name",
    "tax_id",
    "cr_number",
    "cr_office",
    "category",
    "city",
    "governorate",
    "contact_name",
    "contact_mobile",
    "contact_email",
    "bank_name",
    "iban",
]


def validate_required_fields(supplier):
    """Return the names of all missing required fields."""

    missing_fields = []

    for field in REQUIRED_FIELDS:
        value = getattr(supplier, field)

        if value is None or not str(value).strip():
            missing_fields.append(field)

    return missing_fields
def normalize_arabic_digits(value: str) -> str:
    """Convert Arabic-Indic digits into ASCII digits."""

    arabic_digits = "٠١٢٣٤٥٦٧٨٩"
    english_digits = "0123456789"

    translation_table = str.maketrans( # creates a mapping between the two digit sequences
        arabic_digits,
        english_digits
    )

    return value.translate(translation_table)


def remove_spaces_and_dashes(value: str) -> str:
    """Remove spaces and dashes from a value."""

    return value.replace(" ", "").replace("-", "")

def validate_tax_id(tax_id: str) -> bool:
    """Check whether the supplier Tax ID is valid."""

    normalized_tax_id = normalize_text(tax_id)

    if len(normalized_tax_id) != 9:
        return False

    if not normalized_tax_id.isdigit():
        return False

    return True

def validate_cr_number(cr_number: str) -> bool:
    """Check whether the commercial registration number is valid."""

    normalized_cr = normalize_text(cr_number)

    if not normalized_cr.isdigit():
        return False

    if not 4 <= len(normalized_cr) <= 6:
        return False

    return True
def normalize_text(value: str) -> str:
    """Convert Arabic digits and remove spaces and dashes."""

    value = normalize_arabic_digits(value)
    value = remove_spaces_and_dashes(value)

    return value

def validate_cr_office(cr_office: str) -> bool:
    """Check whether the CR office is in the allowed list."""

    normalized_office = cr_office.strip().lower()

    # Remove descriptive suffixes without changing the office name.
    for suffix in (" registry office", " office"):
        if normalized_office.endswith(suffix):
            normalized_office = normalized_office[:-len(suffix)].strip()
            break

    allowed_offices = {
        office.lower() for office in ALLOWED_CR_OFFICES
    }

    return normalized_office in allowed_offices
def normalize_iban(iban: str) -> str:
    """Normalize an Egyptian IBAN."""

    return normalize_text(iban).upper()

def validate_iban_structure(iban: str) -> bool:
    """Check the basic structure of an Egyptian IBAN."""

    normalized_iban = normalize_iban(iban)

    if len(normalized_iban) != 29:
        return False

    if not normalized_iban.startswith("EG"):
        return False

    if not normalized_iban[2:].isdigit():
        return False

    return True


def iban_letter_to_number(char: str) -> str:
    """Convert an IBAN letter into its numeric representation."""

    return str(ord(char) - ord("A") + 10)

def rearrange_iban(iban: str) -> str:
    """Move the first four IBAN characters to the end."""

    return iban[4:] + iban[:4]
def convert_iban_letters(iban: str) -> str:
    """Convert IBAN letters into numbers."""

    result = ""

    for char in iban:
        if char.isalpha():
            result += iban_letter_to_number(char)
        else:
            result += char

    return result

def calculate_iban_remainder(iban: str) -> int:
    """Calculate the Mod-97 remainder of an IBAN."""

    rearranged_iban = rearrange_iban(iban)

    numeric_iban = convert_iban_letters(rearranged_iban)

    remainder = int(numeric_iban) % 97

    return remainder

def validate_iban(iban: str) -> bool:
    """Validate an Egyptian IBAN."""

    normalized_iban = normalize_iban(iban)

    if not validate_iban_structure(normalized_iban):
        return False

    remainder = calculate_iban_remainder(normalized_iban)

    return remainder == 1

def extract_bank_code(iban: str) -> str:
    """Extract the bank code from a normalized Egyptian IBAN."""

    return iban[4:8]
def normalize_bank_name(bank_name: str) -> str:
    """Normalize a bank name by removing a trailing branch description."""

    normalized_name = bank_name.strip().lower()

    if "," in normalized_name:
        bank_name_part, suffix = normalized_name.rsplit(",", 1)

        if suffix.strip().endswith(" branch"):
            normalized_name = bank_name_part.strip()

    return normalized_name
def validate_bank_name(bank_name: str, iban: str) -> bool:
    """Check whether the bank name matches the IBAN bank code."""

    normalized_iban = normalize_iban(iban)

    bank_code = extract_bank_code(normalized_iban)

    expected_bank_name = BANK_CODES.get(bank_code)

    if expected_bank_name is None:
        return False

    return normalize_bank_name(bank_name) == normalize_bank_name(expected_bank_name)
def validate_mobile(mobile: str) -> bool:
    """Validate an Egyptian mobile number."""

    mobile = normalize_text(mobile)

    if mobile.startswith("0020"):
        mobile = mobile[4:]
        mobile = "0" + mobile

    elif mobile.startswith("+20"):
        mobile = mobile[3:]
        mobile = "0" + mobile

    return (
        len(mobile) == 11
        and mobile.isdigit()
        and mobile[:3] in {"010", "011", "012", "015"}
    )
def validate_email(email: str) -> bool:
    """Check the basic email format."""

    email = email.strip()

    if email.count("@") != 1:
        return False

    name, domain = email.split("@")

    if not name:
        return False

    if "." not in domain:
        return False

    if domain.startswith(".") or domain.endswith("."):
        return False

    return True
def is_free_email_domain(email: str) -> bool:
    """Check whether the email uses a free mailbox domain."""

    domain = email.strip().split("@")[1].lower()

    return domain in FREE_EMAIL_DOMAINS

def validate_category(category: str) -> bool:
    """Check whether the supplier category is supported."""

    return category.strip().lower() in VALID_CATEGORIES

def validate_conflicts(conflicts: list) -> bool:
    """Check whether there are unresolved field conflicts."""

    return len(conflicts) == 0









# Tests
# print(validate_conflicts([]))  

# conflicts = [
#     FieldConflict(
#         field="tax_id",
#         values=["123456789", "987654321"]
#     )
# ]

# print(validate_conflicts(conflicts))  














# print(validate_email("salma@gmail.com"))          
# print(validate_email("supplier@company.com"))    
# print(validate_email("supplier.company.com"))     
# print(validate_email("supplier@@company.com"))    
# print(validate_category("IT"))  
# print(is_free_email_domain("salma@gmail.com"))    
# print(is_free_email_domain("supplier@company.com")) 
# print(validate_mobile("0100 482 3391"))       
# print(validate_mobile("+20 100 482 3391"))   
# print(validate_mobile("0020 100 482 3391"))   
# print(validate_mobile("02 12345678"))         
# print(validate_mobile("0190 482 3391"))     
# iban = "EG81 0011 5306 2601 8159 0830 1661 3"

# print(validate_bank_name("Delta Commercial Bank", iban))
# print(validate_bank_name("Nile Capital Bank", iban))
# print(validate_bank_name("Unknown Bank", iban))
# print(extract_bank_code(
#     normalize_iban("EG81 0023 5306 2601 8159 0830 1661 3")
# ))
# print(convert_iban_letters("0011530626018159083016613EG81"))
# valid_iban = "EG81 0011 5306 2601 8159 0830 1661 3"

# print(calculate_iban_remainder(normalize_iban(valid_iban)))
# valid_iban = "EG81 0011 5306 2601 8159 0830 1661 3"
# invalid_iban = "EG90 0011 5306 2601 8159 0830 1661 3"

# print(validate_iban(valid_iban))
# print(validate_iban(invalid_iban))
# print(rearrange_iban("EG810011530626018159083016613"))
# print(normalize_text("٠١٠٠ ٤٨٢-٣٣٩١"))
# print(validate_tax_id("318-402-557"))
# print(validate_tax_id("٣١٨ ٤٠٢ ٥٥٧"))
# print(validate_tax_id("31840255"))
# print(validate_tax_id("31840AB57"))
# print(validate_cr_number("48213"))
# print(validate_cr_number("123"))
# print(validate_cr_number("1234567"))
# print(validate_cr_number("12AB5"))
# print(validate_cr_office("Alexandria"))
# print(validate_cr_office("alexandria"))
# print(validate_cr_office("  Cairo  "))
# print(validate_cr_office("Unknown City"))
#print(normalize_iban("eg81 0011 5306 2601 8159 0830 1661 3"))
# print(validate_iban_structure(
#     "EG81 0011 5306 2601 8159 0830 1661 3"
# ))

# print(validate_iban_structure(
#     "EG81 0011 5306 ABC1 8159 0830 1661 3"
# ))

# print(validate_iban_structure(
#     "US81 0011 5306 2601 8159 0830 1661 3"
# ))
# print(iban_letter_to_number("E"))
# print(iban_letter_to_number("G"))
# print(iban_letter_to_number("A"))