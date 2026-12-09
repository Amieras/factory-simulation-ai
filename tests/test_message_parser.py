from planner.message_parser import classify_message


def test_breakdown_message():
    message = {
        "id": 1,
        "day": 1,
        "from": "Factory Manager",
        "channel": "email",
        "text": "Machine S2 is down due to a breakdown."
    }

    result = classify_message(message)

    assert result["event_type"] == "breakdown"
    assert result["review_required"] is True


def test_supplier_delay_message():
    message = {
        "id": 2,
        "day": 1,
        "from": "Supplier",
        "channel": "email",
        "text": "Supplier shipment delayed."
    }

    result = classify_message(message)

    assert result["event_type"] == "supplier_delay"


def test_unknown_message_requires_review():
    message = {
        "id": 3,
        "day": 1,
        "from": "Manager",
        "channel": "email",
        "text": "Please check the production report."
    }

    result = classify_message(message)

    assert result["event_type"] == "unknown"
    assert result["review_required"] is True


def test_multiple_events_require_review():
    message = {
        "id": 4,
        "day": 1,
        "from": "Manager",
        "channel": "email",
        "text": "Machine down and supplier shipment delayed."
    }

    result = classify_message(message)

    assert result["event_type"] == "multiple_possible_events"
    assert result["review_required"] is True

def test_extract_numbers():
    message = {
        "id": 5,
        "day": 2,
        "from": "Supplier",
        "channel": "email",
        "text": "Shipment delayed by 500 units until day 5."
    }

    result = classify_message(message)

    assert result["extracted_numbers"] == [500, 5]


def test_sender_from_underscore_field():
    message = {
        "id": 6,
        "day": 2,
        "from_": "Production Manager",
        "channel": "email",
        "text": "Machine breakdown reported."
    }

    result = classify_message(message)

    assert result["sender"] == "Production Manager"
