
from modules.detector import detect_pii
from modules.masker import mask_pii
from modules.risk_score import calculate_risk


# =====================================
# TEST 1: ORIGINAL PII DETECTION
# =====================================

sample_text = """
My name is Taran.
My email is taran@example.com.
My phone number is +91 90000 00000.
My PAN is ABCDE1234F.
My Aadhaar is 1234 5678 9012.
"""

print("\n--- ORIGINAL TEXT ---")
print(sample_text)

results = detect_pii(sample_text)

print("\n--- PII DETECTION RESULTS ---")

for item in results:
    print(item)


masked_text = mask_pii(sample_text, results)

print("\n--- MASKED TEXT ---")
print(masked_text)

risk = calculate_risk(results)

print("\n--- RISK SCORE ---")
print(risk)


# =====================================
# TEST 2: ORIGINAL REGEX TESTS
# =====================================

print("\n--- ORIGINAL TEST SUMMARY ---")

for label in ["EMAIL", "PHONE", "PAN", "AADHAAR"]:

    found = any(
        item["label"] == label
        for item in results
    )

    print(f"{label}: {'PASS' if found else 'FAIL'}")


# =====================================
# TEST 3: PERSON DETECTION
# =====================================

print("\n--- PERSON DETECTION TEST ---")

person_text = "My name is Taran."
person_results = detect_pii(person_text)

person_found = any(
    item["label"] == "PERSON"
    for item in person_results
)

print(
    f"PERSON DETECTION: "
    f"{'PASS' if person_found else 'FAIL'}"
)


# =====================================
# TEST 4: LOCATION DETECTION
# =====================================

print("\n--- LOCATION DETECTION TEST ---")

location_text = "I live in Delhi."
location_results = detect_pii(location_text)

location_found = any(
    item["label"] in ["GPE", "LOC"]
    for item in location_results
)

print(
    f"LOCATION DETECTION: "
    f"{'PASS' if location_found else 'FAIL'}"
)


# =====================================
# TEST 5: NORMAL TEXT
# =====================================


# =====================================
# TEST 5: NORMAL TEXT
# =====================================

print("\n--- NORMAL TEXT TEST ---")

normal_text = "Hello, how are you today?"

# Detect PII first
normal_results = detect_pii(normal_text)

# Check false positives
normal_pass = len(normal_results) == 0

print(
    f"NO PII FALSE POSITIVE: "
    f"{'PASS' if normal_pass else 'FAIL'}"
)


# =====================================
# NORMAL TEXT DEBUGGING
# =====================================

print("\n--- NORMAL TEXT DEBUG ---")

print("Input:", normal_text)
print("Normal results:", repr(normal_results))
print("Result count:", len(normal_results))

if normal_results:

    print("Detected entities:")

    for item in normal_results:
        print("Label:", item.get("label"))
        print("Text:", item.get("text"))
        print("Full result:", item)

else:
    print("No entities detected.")


# =====================================
# NORMAL TEXT DEBUGGING
# =====================================

print("\n--- NORMAL TEXT DEBUG ---")

print("Input:", normal_text)

if normal_results:
    print("Detected entities:")

    for item in normal_results:
        print(item)

else:
    print("No entities detected.")


# =====================================
# TEST 6: EMPTY INPUT
# =====================================

print("\n--- EMPTY INPUT TEST ---")

empty_results = detect_pii("")

empty_pass = empty_results == []

print(
    f"EMPTY INPUT: "
    f"{'PASS' if empty_pass else 'FAIL'}"
)


# =====================================
# TEST 7: MULTIPLE PII IN ONE SENTENCE
# =====================================

print("\n--- MULTIPLE PII TEST ---")

multiple_text = (
    "Email taran@example.com and "
    "phone +91 90000 00000."
)

multiple_results = detect_pii(multiple_text)

email_found = any(
    item["label"] == "EMAIL"
    for item in multiple_results
)

phone_found = any(
    item["label"] == "PHONE"
    for item in multiple_results
)

multiple_pass = email_found and phone_found

print(
    f"MULTIPLE PII: "
    f"{'PASS' if multiple_pass else 'FAIL'}"
)


# =====================================
# FINAL TEST SUMMARY
# =====================================

tests = {
    "EMAIL": any(x["label"] == "EMAIL" for x in results),
    "PHONE": any(x["label"] == "PHONE" for x in results),
    "PAN": any(x["label"] == "PAN" for x in results),
    "AADHAAR": any(x["label"] == "AADHAAR" for x in results),
    "PERSON": person_found,
    "LOCATION": location_found,
    "NORMAL TEXT": normal_pass,
    "EMPTY INPUT": empty_pass,
    "MULTIPLE PII": multiple_pass,
}

passed = sum(tests.values())
total = len(tests)

print("\n========== FINAL TEST SUMMARY ==========")

for name, status in tests.items():
    print(f"{name}: {'PASS' if status else 'FAIL'}")

print("----------------------------------------")
print(f"TOTAL: {passed}/{total} TESTS PASSED")

if passed == total:
    print("ALL TESTS PASSED SUCCESSFULLY!")
else:
    print("SOME TESTS NEED ATTENTION.")

print("========================================")
