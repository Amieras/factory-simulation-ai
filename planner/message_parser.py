import re


PATTERNS = {
    "breakdown": [
        r"\bbreakdown\b",
        r"\bfault\b",
        r"\bmachine\b.*\bdown\b",
        r"\boven\b.*\bdown\b",
        r"\btester\b.*\boffline\b",
        r"\bstation\b.*\bdown\b",
    ],
    "supplier_delay": [
        r"\bsupplier\b.*\bdelay\b",
        r"\bdelayed\b",
        r"\bport congestion\b",
        r"\btruck breakdown\b",
        r"\bshipment\b.*\blate\b",
    ],
    "bom_change": [
        r"\bec[nN]\b",
        r"\breplace(?:d|ment)?\b",
        r"\bcomponent\b.*\bchange\b",
        r"\bnew component\b",
    ],
    "quality_hold": [
        r"\bquality hold\b",
        r"\bquarantine\b",
        r"\bquality issue\b",
        r"\bheld stock\b",
    ],
    "yield_drop": [
        r"\byield\b",
        r"\bscrap rate\b",
        r"\bscrap increased\b",
    ],
    "new_order": [
        r"\bnew order\b",
        r"\bcreated\b",
        r"\bneed \d+ pcs\b",
        r"\bmust ship\b",
        r"\burgent\b",
        r"\bpriority high\b",
    ],
    "change_order": [
        r"\breduce\b",
        r"\bincrease\b",
        r"\bcancel(?:led|lation)?\b",
        r"\bchange order\b",
        r"\bquantity\b.*\bchange\b",
    ],
}


def classify_message(message):
    """Classify a factory message using transparent keyword rules."""
    text = (message.get("text") or "").strip()
    normalized = text.lower()

    matches = []

    for event_type, patterns in PATTERNS.items():
        if any(re.search(pattern, normalized) for pattern in patterns):
            matches.append(event_type)

        if len(matches) == 1:
            event_type = matches[0]
            confidence = "medium"
        elif len(matches) > 1:
            event_type = "multiple_possible_events"
            confidence = "low"
        else:
            event_type = "unknown"
            confidence = "low"

        # Every incoming operational message requires human review.
        review_required = True

    return {
        "message_id": message.get("id"),
        "day": message.get("day"),
        "sender": message.get("from_") or message.get("from"),
        "channel": message.get("channel"),
        "original_text": text,
        "event_type": event_type,
        "possible_types": matches,
        "confidence": confidence,
        "review_required": review_required,
        "extracted_numbers": [
            int(number) for number in re.findall(r"\b\d+\b", text)
        ],
    }


def parse_inbox(inbox):
    """Return one structured record for each inbox message."""
    return [classify_message(message) for message in inbox]
