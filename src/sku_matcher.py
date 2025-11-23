# src/sku_matcher.py
import pandas as pd
from rapidfuzz import process, fuzz
from collections import defaultdict

def load_skus(sku_csv_path: str):
    """
    Load SKU list from CSV file.
    Handles multiple descriptions per SKU.
    Returns:
        sku_dict: { sku_code: [description1, description2, ...] }
        sku_codes: list of all SKU codes
    """
    # Read CSV
    sku_df = pd.read_csv(
        sku_csv_path,
        encoding='latin1',
        header=None,
        names=['sku', 'description'],
        usecols=[0,1],
        on_bad_lines='skip'
    )

    # Upper-case & strip for consistency
    sku_df['sku'] = sku_df['sku'].astype(str).str.upper().str.strip()
    sku_df['description'] = sku_df['description'].astype(str).str.upper().str.strip()

    # Group all descriptions per SKU
    sku_dict = defaultdict(list)
    for _, row in sku_df.iterrows():
        sku_dict[row['sku']].append(row['description'])

    # Deduplicate descriptions
    for sku in sku_dict:
        sku_dict[sku] = list(set(sku_dict[sku]))

    # List of all SKUs
    sku_codes = list(sku_dict.keys())
    return sku_dict, sku_codes


def match_sku(sku_token: str, sku_codes: list, threshold=80):
    """
    Matches a SKU token against the SKU codes list.
    Returns best match and similarity score if above threshold.
    """
    sku_token = sku_token.upper().strip()
    match = process.extractOne(sku_token, sku_codes, scorer=fuzz.ratio)
    if match and match[1] >= threshold:
        return match[0], match[1]
    return None, None


def match_description(description: str, sku_descriptions: list, threshold=80):
    """
    Optionally fuzzy-match a description against a list of descriptions for a SKU.
    """
    description = description.upper().strip()
    match = process.extractOne(description, sku_descriptions, scorer=fuzz.token_sort_ratio)
    if match and match[1] >= threshold:
        return match[0], match[1]
    return None, None
