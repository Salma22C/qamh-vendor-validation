from src.lookup_tool import normalize_vendor_name, names_match,lookup_vendor
def test_normalize_vendor_name():
    result = normalize_vendor_name(
        "El Nour Bakery Ingredients S.A.E."
    )

    assert result == "nour bakery ingredients"


def test_names_match():
    result = names_match(
        "El Nour Bakery Ingredients S.A.E.",
        "Nour Bakery Ingredients LLC"
    )

    assert result is True


def test_names_do_not_match():
    result = names_match(
        "El Nour Bakery Ingredients",
        "Alexandria Packaging Company"
    )

    assert result is False

def test_lookup_vendor():
    matches = lookup_vendor(
        tax_id="712331211",
        iban="EG050011778570428830502944939",
        name="Saad Plastics S.A.E."
    )

    print("MATCHES:", matches)

    assert len(matches) >= 1
    assert matches[0]["vendor_id"] == "V-10001"
    assert matches[0]["status"] == "active"

# Match by tax ID only
def test_lookup_by_tax_id():
    matches = lookup_vendor(
        tax_id="712331211",
        iban="EG000000000000000000000000000",
        name="Completely Different Company"
    )

    assert any(v["vendor_id"] == "V-10001" for v in matches)

# Match by IBAN only
def test_lookup_by_iban():    
    matches = lookup_vendor(        
        tax_id="999999999",        
        iban="EG050011778570428830502944939",
        name="Completely Different Company" )    
    assert any(v["vendor_id"] == "V-10001" for v in matches)


# Match by name only

def test_lookup_by_name():
    matches = lookup_vendor(
        tax_id="999999999",
        iban="EG000000000000000000000000000",
        name="Saad Plastics S.A.E."
    )

    assert any(v["vendor_id"] == "V-10001" for v in matches)

def test_lookup_no_match():
    matches = lookup_vendor(
        tax_id="999999999",
        iban="EG000000000000000000000000000",
        name="Unrelated Business"
    )

    assert matches == []