# src/sku_utils.py
import pandas as pd
from functools import lru_cache

@lru_cache(maxsize=1)
def load_skus(path="data/Item_data_SKU_cleaned.csv", encoding="latin1"):
    rows = []
    expected_cols = 7   # your file has 7 fields

    with open(path, "r", encoding=encoding, errors="ignore") as f:
        header = f.readline().strip()
        header_cols = header.split("\t") if "\t" in header else header.split(",")

        # Normalize header length
        header_cols = header_cols[:expected_cols] + [""] * (expected_cols - len(header_cols))

        for line in f:
            line = line.strip()
            if not line:
                continue

            # Try TSV first
            if "\t" in line:
                parts = line.split("\t")
            else:
                parts = line.split(",")

            # Ensure EXACT number of columns (trim or pad)
            if len(parts) > expected_cols:
                parts = parts[:expected_cols]
            elif len(parts) < expected_cols:
                parts += [""] * (expected_cols - len(parts))

            rows.append(parts)

    df = pd.DataFrame(rows, columns=header_cols)

    # Standardize column names
    df.columns = [c.strip() or f"col{i}" for i, c in enumerate(df.columns)]

    # Detect SKU column
    possible_sku_cols = [
        c for c in df.columns
        if c.lower() in ("sku", "part_number", "part number", "code")
    ]
    sku_col = possible_sku_cols[0] if possible_sku_cols else df.columns[0]
    df = df.rename(columns={sku_col: "sku"})

    # Detect description column
    if "description" not in df.columns:
        for c in df.columns:
            if "desc" in c.lower():
                df = df.rename(columns={c: "description"})
                break

    if "description" not in df.columns:
        df["description"] = ""

    df["sku"] = df["sku"].astype(str)
    df["description"] = df["description"].astype(str)

    return df
