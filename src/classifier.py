# src/classifier.py
import re

# Keywords to detect spare-part requests
KEYWORDS = [
    "replacement", "lead time", "urgent", "stock",
    "available", "part", "new", "send"
]

# SKU regex pattern: 8 digits
SKU_PATTERN = re.compile(r'\b\d{8}\b')


def is_spare_part(message: str) -> bool:
    """
    Returns True if the message likely concerns a spare-part request
    """
    message_lower = message.lower()
    has_keyword = any(k in message_lower for k in KEYWORDS)
    has_sku = bool(SKU_PATTERN.search(message))
    return has_keyword or has_sku


def explain_message(message: str):
    """
    Returns explanation for why a message is flagged and any SKU tokens found
    """
    message_lower = message.lower()
    found_keywords = [k for k in KEYWORDS if k in message_lower]
    sku_tokens = SKU_PATTERN.findall(message)
    reason_parts = []
    if found_keywords:
        reason_parts.append(f"Contains keywords: {found_keywords}")
    if sku_tokens:
        reason_parts.append(f"Contains SKU(s): {sku_tokens}")
    reason = "; ".join(reason_parts) if reason_parts else "No clear reason found"
    return reason, sku_tokens
