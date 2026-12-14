import re
from langsmith import traceable
from dotenv import load_dotenv
from langsmith import Client
load_dotenv()

client = Client()

class PIIDetector:
    """Detect and mask personally identifiable information."""

    PATTERNS = {
        "email": r"\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Z|a-z]{2,}\b",
        "phone": r"\b\d{3}[-.]?\d{3}[-.]?\d{4}\b",
        "ssn": r"\b\d{3}-\d{2}-\d{4}\b",
        "credit_card": r"\b\d{4}[-\s]?\d{4}[-\s]?\d{4}[-\s]?\d{4}\b",
        "ip_address": r"\b\d{1,3}\.\d{1,3}\.\d{1,3}\.\d{1,3}\b",
    }
    @traceable(name="detect", description="Detect PII in text.")
    def detect(self, text: str) -> dict[str, list[str]]:
        """Detect PII in text."""
        found = {}
        for pii_type, pattern in self.PATTERNS.items():
            matches = re.findall(pattern, text)
            if matches:
                found[pii_type] = matches
        return found

    @traceable(name="mask", description="Mask PII in text.")
    def mask(self, text: str) -> str:
        """Mask PII in text."""
        masked = text
        for pii_type, pattern in self.PATTERNS.items():
            if pii_type == "email":
                masked = re.sub(pattern, "[EMAIL REDACTED]", masked)
            elif pii_type == "phone":
                masked = re.sub(pattern, "[PHONE REDACTED]", masked)
            elif pii_type == "ssn":
                masked = re.sub(pattern, "[SSN REDACTED]", masked)
            elif pii_type == "credit_card":
                masked = re.sub(pattern, "[CARD REDACTED]", masked)
            elif pii_type == "ip_address":
                masked = re.sub(pattern, "[IP REDACTED]", masked)
        return masked


@traceable(name="demo_pii_detection", description="Demonstrate PII detection and masking.")
def demo_pii_detection():
    """Demonstrate PII detection and masking."""

    detector = PIIDetector()

    text = """
    Please contact Asadullah AI at asadullaai@gmail.com or call 555-123-4567.
    His SSN is 123-45-6789 and card number is 4111-1111-1111-1111.
    """

    print("\nPII Detection Demo:\n")
    print(f"Original: {text}")

    found = detector.detect(text)
    print(f"\nDetected PII: {found}")

    masked = detector.mask(text)
    print(f"\nMasked: {masked}")


if __name__ == "__main__":
    try:
        demo_pii_detection()
    finally:
        client.flush()