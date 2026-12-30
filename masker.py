
from modules.detector import detect_pii


def mask_text(text, entities=None):
    if not isinstance(text, str) or not text:
        return text

    if entities is None:
        entities = detect_pii(text)

    valid_entities = []

    for item in entities:
        start = item.get("start")
        end = item.get("end")
        label = item.get("label", "SENSITIVE")

        if (
            isinstance(start, int)
            and isinstance(end, int)
            and 0 <= start < end <= len(text)
        ):
            valid_entities.append((start, end, label))

    # Remove overlapping detections
    valid_entities.sort(key=lambda x: (x[0], -(x[1] - x[0])))

    filtered = []
    last_end = -1

    for start, end, label in valid_entities:
        if start >= last_end:
            filtered.append((start, end, label))
            last_end = end

    # Replace from right to left
    result = text

    for start, end, label in reversed(filtered):
        result = result[:start] + "[REDACTED]" + result[end:]

    return result