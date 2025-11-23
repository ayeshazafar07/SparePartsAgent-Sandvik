# src/backend.py
import uuid
from datetime import datetime
from . import classifier
from . import sku_matcher
from src.storage import append_flagged_message

# load SKU DB once
SKU_DICT, SKU_CODES = sku_matcher.load_skus("data/Item_data_SKU_cleaned.csv")

def process_message(team: str, sender: str, text: str):
    """
    Process message: classify & match SKUs. If flagged, persist via storage.append_flagged_message.
    Returns dict with processing result.
    """
    timestamp = datetime.utcnow().isoformat()
    reason, sku_tokens = classifier.explain_message(text)
    is_flagged = classifier.is_spare_part(text)

    matched_skus = []
    # Try tokens first
    for tok in sku_tokens:
        sku_match, score = sku_matcher.match_sku(tok, SKU_CODES)
        if sku_match:
            # description matches for better explainability
            desc_matches = []
            for desc in SKU_DICT.get(sku_match, []):
                m_desc, m_score = sku_matcher.match_description(text, [desc])
                if m_desc:
                    desc_matches.append(f"{m_desc} ({m_score}%)")
            matched_skus.append({"sku": sku_match, "score": score, "description_matches": desc_matches})

    result = {
        "id": str(uuid.uuid4()),
        "timestamp": timestamp,
        "team": team,
        "sender": sender,
        "text": text,
        "flagged": bool(is_flagged),
        "matched_skus": matched_skus,
        "reason": reason,
        "handled": False
    }

    if is_flagged:
        append_flagged_message(result)   # persist for Mikko
    return result
