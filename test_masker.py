
from modules.detector import detect_pii
from modules.masker import mask_text


text = """Hello, my name is Rahul Sharma.
My email is rahul@example.com.
My phone number is 9876543210.
My date of birth is 12/05/2005.
My Aadhaar number is 1234 5678 9012."""

findings = detect_pii(text)

print("\nDetected Information:")
for item in findings:
    print(item["label"], ":", item["text"])

print("\nMasked Text:")
print(mask_text(text, findings))
