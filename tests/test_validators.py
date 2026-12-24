from src.validators import (
    validate_cr_office,
    validate_iban,
    validate_tax_id,
    validate_cr_number,
    validate_mobile,
    validate_bank_name,
    normalize_bank_name,
)
def test_cr_office_with_registry_suffix():
    assert validate_cr_office("10th of Ramadan registry office")


def test_cr_office_without_suffix():
    assert validate_cr_office("10th of Ramadan")


def test_invalid_cr_office():
    assert not validate_cr_office("Unknown City")


def test_cr_office_with_office_suffix():
    assert validate_cr_office("Fayoum office")


def test_valid_iban_from_assignment():
    assert validate_iban("EG81 0011 5306 2601 8159 0830 1661 3")


def test_invalid_iban_check_digits_from_assignment():
    assert not validate_iban("EG90 0011 5306 2601 8159 0830 1661 3")

def test_valid_tax_id_with_dashes():
    assert validate_tax_id("318-402-557")


def test_invalid_tax_id_with_letters():
    assert not validate_tax_id("318-40A-557")

def test_valid_cr_number():
    assert validate_cr_number("48213")


def test_invalid_cr_number_too_short():
    assert not validate_cr_number("123")

def test_valid_egyptian_mobile():
    assert validate_mobile("01012345678")


def test_invalid_mobile_wrong_prefix():
    assert not validate_mobile("01312345678")


def test_valid_mobile_with_country_code():
    assert validate_mobile("+201012345678")


def test_invalid_mobile_wrong_length():
    assert not validate_mobile("0101234567")

def test_bank_name_without_branch():
    assert validate_bank_name(
        "Delta Commercial Bank",
        "EG17 0011 0263 6731 7787 8114 2803"
    )


def test_bank_name_with_branch():
    assert validate_bank_name(
        "Delta Commercial Bank, 10th of Ramadan branch",
        "EG17 0011 0263 6731 7787 8114 2803"
    )


def test_bank_name_mismatch():
    assert not validate_bank_name(
        "Nile Capital Bank",
        "EG17 0011 0263 6731 7787 8114 2803"
    )


def test_unknown_bank_name():
    assert not validate_bank_name(
        "Unknown Bank",
        "EG17 0011 0263 6731 7787 8114 2803"
    )