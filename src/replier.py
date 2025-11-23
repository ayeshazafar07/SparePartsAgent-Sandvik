# src/replier.py
import os
import json
from typing import Dict, Any, Optional
from src.sku_utils import load_skus

USE_OPENAI = True  # set True if you want to enable OpenAI calls
OPENAI_API_KEY = os.environ.get("OPENAI_API_KEY")

# Optional OpenAI wrapper
def call_openai(prompt: str, model="gpt-3.5-turbo", max_tokens=150, temperature=0.2) -> str:
    import openai
    openai.api_key = OPENAI_API_KEY
    messages = [
        {"role": "system", "content": "You are a helpful assistant that writes short, factual customer replies about spare parts."},
        {"role": "user", "content": prompt}
    ]
    resp = openai.ChatCompletion.create(model=model, messages=messages, max_tokens=max_tokens, temperature=temperature)
    return resp.choices[0].message.content.strip()


def _extract_sku_info(sku_val: str, sku_df=None) -> Optional[Dict[str, str]]:
    """
    Extract SKU info from sku_df. Returns dict with keys: sku, description
    """
    if sku_df is None:
        sku_df = load_skus()
    sku_val = str(sku_val).strip()
    row = sku_df[sku_df["sku"].str.strip() == sku_val]
    if not row.empty:
        return {"sku": row.iloc[0]["sku"], "description": row.iloc[0]["description"]}
    return None


def _template_reply(flag_row: Dict[str, Any], sku_df=None) -> Dict[str, Any]:
    """
    Return a suggestion dict: {'text': str, 'confidence': float, 'explanation': str}
    """
    # Parse matched SKUs
    matched = []
    try:
        matched = json.loads(flag_row.get("matched_skus_json") or "[]")
    except Exception:
        matched = []

    sender = flag_row.get("sender") or ""

    sku_info = None
    if matched:
        first = matched[0]
        sku_val = first.get("sku") or first.get("match")
        sku_info = _extract_sku_info(sku_val, sku_df)

    if sku_info:
        text = (
            f"Hi {sender}, thanks — based on your message I found part **{sku_info['sku']}** "
            f"({sku_info.get('description','no description')}). Could you confirm the machine model so I can check compatibility and lead time?"
        )
        confidence = float(first.get("score", 80)) / 100.0 if first.get("score") else 0.8
        explanation = f"Match score {first.get('score','N/A')}."
    else:
        reason = flag_row.get("reason", "")
        text = (
            f"Hi {sender}, thanks for the question. I saw you are asking about spare parts — "
            f"can you provide any part number, photo, or more detail so I can look it up?"
        )
        confidence = 0.5
        explanation = f"Reason: {reason}"

    return {"text": text, "confidence": confidence, "explanation": explanation}


def generate_suggestion(flag_row: Dict[str, Any], use_llm: Optional[bool] = None, sku_df=None) -> Dict[str, Any]:
    """
    Return suggestion dict: {text, confidence (0-1), explanation}
    """
    if use_llm is None:
        use_llm = USE_OPENAI and (OPENAI_API_KEY is not None)

    if sku_df is None:
        sku_df = load_skus()

    # Template-based suggestion
    suggestion = _template_reply(flag_row, sku_df)

    if use_llm:
        prompt = f"""
You are an assistant that writes a short (1-2 sentence), factual reply to a customer/team query about spare parts.
Context:
- Original message: {flag_row.get("text")}
- Sender: {flag_row.get("sender")}
- Team: {flag_row.get("team")}
- Matched SKUs: {flag_row.get("matched_skus_json")}
- Reason: {flag_row.get("reason")}
Your reply should:
- Mention the sender by name ("Hi {flag_row.get('sender')}, ...")
- State the SKU found and its description (if available)
- If uncertain, ask 1 concrete follow-up (model, photo, or confirm SKU)
- Provide a short confidence estimate as a percent with explanation (e.g. "Confidence: 85% — matched SKU code and term 'replacement'").
Keep reply short (<= 2 sentences).
"""
        try:
            llm_out = call_openai(prompt)
            suggestion = {
                "text": llm_out,
                "confidence": suggestion["confidence"],
                "explanation": suggestion["explanation"] + " (LLM refined)"
            }
        except Exception as e:
            suggestion["explanation"] += f" (LLM failed: {e})"

    return suggestion
