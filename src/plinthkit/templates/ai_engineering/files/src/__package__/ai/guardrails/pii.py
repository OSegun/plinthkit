"""Redact common personal data before text is logged or sent to a model.

Data protection laws (for example the GDPR and Nigeria's NDPA) require
personal data to be minimised. Redacting email addresses and phone numbers
before text leaves the system is a simple first control. Pattern matching
does not catch everything: review what data the project handles and add
checks for it.
"""

import re

_EMAIL = re.compile(r"[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}")
_PHONE = re.compile(r"(?<!\w)\+?\d[\d\s().-]{7,}\d(?!\w)")


def redact_pii(text: str) -> str:
    """Replace email addresses and phone numbers with placeholders."""
    text = _EMAIL.sub("[EMAIL]", text)
    return _PHONE.sub("[PHONE]", text)
