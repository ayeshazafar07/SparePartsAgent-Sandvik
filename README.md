# SpareParts Helper — Streamlit App

A Streamlit-based application that analyzes customer/team messages, detects SKU-related inquiries, flags them, and allows superusers to review and reply with AI-generated suggestions.

## Features

### Message Monitoring
* Reads incoming group messages
* Detects SKU references, compatibility questions, and unclear part queries
* Stores flagged messages in outputs/flagged_messages.csv

### Part / SKU Matching
* Matches message text with SKU descriptions from data/Item_data_SKU_cleaned.csv
* Generates scores and matched keywords
* Displays clean formatted match results

### AI Suggestion Engine
* Generates short, factual replies using template logic or LLMs
* Displays confidence + explanation
* Editable suggestions before sending

### Superuser Dashboard
* View all flagged messages
* Filters by team or sender
* Highlights rows (green = handled, red = pending)
* One-click "Suggest Reply" and "Send"
* Automatically posts replies into group chat and updates session history

---

## Installation

### 1. Clone the project
bash
git clone <repo_url>
cd SpareParts


### 2. Create a virtual environment
bash
python -m venv venv


*Activate the environment:*

* *Windows:*
bash
  venv\Scripts\activate


* *macOS / Linux:*
bash
  source venv/bin/activate


### 3. Install dependencies
bash
pip install -r requirements.txt


---

## Running the App
bash
streamlit run streamlit_app.py


The app opens automatically in your browser.

---

## SKU Matching Overview

### SKU file format (data/Item_data_SKU_cleaned.csv)
csv
sku,description
00000030,Motor pin compatible with E-series models
00000055,Handlebar mount for older vehicles
00100449,Charging cable for fast charging models


### Matching steps

1. Normalize text
2. Extract keywords
3. Compare with each SKU description
4. Save matched SKUs with scores
5. Store result

---

## Flagging Logic

A message is flagged when it:

* Contains a SKU-like number or key word
* Mentions compatibility (e.g., "fit", "model", "older version")
* Requests identification ("what part is this?")
* Is unclear or incomplete

### Stored flag record

id,team,sender,text,matched_skus_json,reason,timestamp,handled


---

## Suggestion Engine Output

### Example returned suggestion
json
{
  "text": "Hi John, based on your message it looks like SKU 00000030 might be relevant...",
  "confidence": 0.88,
  "explanation": "Matched number 30 and term 'pin'"
}

---

## Session State Sync

When a superuser sends a reply:

* The message is added to DB
* Marked handled in flagged_messages.csv
* Added to st.session_state["history_<group>"] and stored in db
* Appears instantly in the group chat UI

*No refresh needed.*

---

## Authentication
Passwords are encrypted and matched at login to grant access.

### Dashboard access
Dashboard only appears for superuser.

---

## Configuration Files

### Item_data_SKU_cleaned.csv
Contains all SKU → description mappings.

### flagged_messages.csv
Persistent log of all flagged messages for easy access.

### database.py
Contains heper functions.

---