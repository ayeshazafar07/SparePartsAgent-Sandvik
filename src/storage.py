# src/storage.py
import csv, os, json
from datetime import datetime

OUTPUT_FILE = os.path.join("outputs", "flagged_messages.csv")
os.makedirs("outputs", exist_ok=True)

# ensure header exists
def ensure_csv_header():
    if not os.path.exists(OUTPUT_FILE):
        with open(OUTPUT_FILE, "w", newline="", encoding="utf-8") as f:
            writer = csv.writer(f)
            writer.writerow(["id","timestamp","team","sender","text","flagged","matched_skus_json","reason","handled"])

def append_flagged_message(msg_obj):
    ensure_csv_header()
    with open(OUTPUT_FILE, "a", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        writer.writerow([
            msg_obj["id"],
            msg_obj["timestamp"],
            msg_obj["team"],
            msg_obj["sender"],
            msg_obj["text"],
            int(msg_obj["flagged"]),
            json.dumps(msg_obj["matched_skus"], ensure_ascii=False),
            msg_obj["reason"],
            int(msg_obj["handled"])
        ])

def read_flagged_messages():
    ensure_csv_header()
    import pandas as pd
    df = pd.read_csv(OUTPUT_FILE, dtype=str)
    # parse matched_skus_json back into python objects
    if "matched_skus_json" in df.columns:
        df["matched_skus"] = df["matched_skus_json"].apply(lambda x: json.loads(x) if pd.notna(x) else [])
    return df
