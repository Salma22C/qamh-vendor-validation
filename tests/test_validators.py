from src.validators import validate_cr_office


def test_cr_office_with_registry_suffix():
    assert validate_cr_office("10th of Ramadan registry office")


def test_cr_office_without_suffix():
    assert validate_cr_office("10th of Ramadan")


def test_invalid_cr_office():
    assert not validate_cr_office("Unknown City")



def test_cr_office_with_office_suffix():
    assert validate_cr_office("Fayoum office")