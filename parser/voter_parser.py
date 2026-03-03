import re


TAMIL_LABELS = {
    "name": ["பெயர்"],
    "relation": ["தந்தையின்", "கணவர்", "தாயின்"],
    "house": ["வீட்டு"],
    "age": ["வயது"],
    "gender": ["ஆண்", "பெண்", "திருநங்கை"],
}


def normalize(lines):

    text = " ".join(lines)

    text = text.replace("\n", " ")
    text = re.sub(r"\s+", " ", text)

    return text


def extract_epic(text):

    m = re.search(r"[A-Z]{3}[0-9]{7}", text)
    return m.group() if m else None


def extract_serial(text):

    m = re.search(r"\b\d{1,4}\b", text)

    if m:
        return m.group()

    return None


def extract_age(text):

    m = re.search(r"வயது\s*[:\-]?\s*(\d{1,3})", text)
    return m.group(1) if m else None


def extract_gender(text):

    for g in TAMIL_LABELS["gender"]:
        if g in text:
            return g
    return None


def extract_name(text):

    m = re.search(r"பெயர்\s*[:\-]?\s*([\u0B80-\u0BFF]+)", text)
    return m.group(1) if m else None


def extract_relation(text):

    patterns = [
        ("தந்தை", r"தந்தையின் பெயர்\s*[:\-]?\s*([\u0B80-\u0BFF]+)"),
        ("கணவர்", r"கணவர் பெயர்\s*[:\-]?\s*([\u0B80-\u0BFF]+)"),
        ("தாய்", r"தாயின் பெயர்\s*[:\-]?\s*([\u0B80-\u0BFF]+)"),
    ]

    for rel_type, pattern in patterns:
        m = re.search(pattern, text)
        if m:
            return rel_type, m.group(1)

    return None, None


def extract_house(text):

    m = re.search(r"எண்\s*[:\-]?\s*([\d\/\-]+)", text)
    return m.group(1) if m else None


def parse_voters(lines):

    text = normalize(lines)
    rel_type, rel_name = extract_relation(text)

    voter = {
        "serial_no": extract_serial(text),
        "voter_id": extract_epic(text),
        "name": extract_name(text),
        "relation_type": rel_type,
        "relation_name": rel_name,
        "house_no": extract_house(text),
        "age": extract_age(text),
        "gender": extract_gender(text),
    }

    # discard garbage block
    if not voter["voter_id"]:
        return None

    return voter
