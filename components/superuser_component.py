import streamlit as st
import pandas as pd
import json
from src.replier import generate_suggestion
from src.sku_utils import load_skus
from src.database import get_group_by_name, add_message  # ensure get_group_by_name exists

def render_superuser_dashboard(user):
    st.markdown("<h1 style='text-align:center;'>Dashboard — Flagged Messages</h1>", unsafe_allow_html=True)

    # Load flagged messages
    path = "outputs/flagged_messages.csv"
    try:
        df = pd.read_csv(path, dtype=str)
    except FileNotFoundError:
        st.info("No flagged messages yet.")
        return
    if df.empty:
        st.info("No flagged messages yet.")
        return

    # Parse matched SKUs
    def format_skus(skus_json):
        try:
            arr = json.loads(skus_json) if isinstance(skus_json, str) else skus_json
        except:
            arr = []
        out = []
        for a in arr:
            sku = a.get("sku")
            score = a.get("score", "")
            desc = ", ".join(a.get("description_matches", []))
            out.append(f"{sku} ({score}%) → {desc}")
        return "\n".join(out)

    df["matched_skus_pretty"] = df["matched_skus_json"].apply(format_skus)
    df["status"] = df["handled"].apply(lambda x: "Handled" if str(x) == "1" else "Pending")
    df["timestamp"] = pd.to_datetime(df["timestamp"], errors='coerce', utc=False)
    df = df.sort_values("timestamp", ascending=False)

    # Filters
    col1, col2 = st.columns(2)
    with col1:
        teams = ["All"] + sorted(df["team"].unique().tolist())
        team_sel = st.selectbox("Select Team", teams)
    with col2:
        senders = ["All"] + sorted(df["sender"].unique().tolist())
        sender_sel = st.selectbox("Select Sender", senders)

    filtered_df = df.copy()
    if team_sel != "All":
        filtered_df = filtered_df[filtered_df["team"] == team_sel]
    if sender_sel != "All":
        filtered_df = filtered_df[filtered_df["sender"] == sender_sel]

    if filtered_df.empty:
        st.info("No messages to show for selected filters.")
        return

    # Display flagged messages table
    display_df = filtered_df[["timestamp","team","sender","id","text","matched_skus_pretty","reason","status"]].copy()
    display_df.rename(columns={
        "timestamp": "Time",
        "team": "Team",
        "sender": "Sender",
        "id": "Message ID",
        "text": "Message",
        "matched_skus_pretty": "Matched Part",
        "reason": "Reason",
        "status": "Status"
    }, inplace=True)

    def highlight_rows(row):
        color = "#5A9F68" if row["Status"] == "Handled" else "#E53935"
        return [f"background-color: {color}; font-size: 14px;" for _ in row]

    st.dataframe(display_df.style.apply(highlight_rows, axis=1), use_container_width=True)

    # Pending Queries
    st.markdown("### Pending Queries")
    unhandled = filtered_df[filtered_df["status"] == "Pending"]
    if unhandled.empty:
        st.info("No pending messages!")
        return

    updated = False
    for idx, row in unhandled.iterrows():
        msg_id = row["id"]
        sender_name = row["sender"]
        group_name = row["team"]
        snippet = row["text"][:70] + ("..." if len(row["text"]) > 70 else "")

        col_cb, col_main = st.columns([1, 9])
        with col_cb:
            key = f"handle_{msg_id}"
            if st.checkbox("", key=key, label_visibility="collapsed"):
                df.loc[df['id'] == msg_id, 'handled'] = "1"
                updated = True

        with col_main:
            st.markdown(f"**{snippet}**  — *{sender_name} ({group_name})*")
            sugg_key = f"sugg_{msg_id}"

            # Suggest reply button
            if st.button("Suggest reply", key=f"suggest_btn_{msg_id}"):
                suggestion = generate_suggestion(row, use_llm=None)
                st.session_state[sugg_key] = suggestion

            # Show suggestion if exists
            if st.session_state.get(sugg_key):
                suggestion = st.session_state[sugg_key]
                st.markdown(f"**Suggested reply** — Confidence: {int(suggestion['confidence']*100)}%")
                st.caption(suggestion.get("explanation",""))

                # Editable text area
                edited = st.text_area("Edit reply", suggestion["text"], key=f"edit_{msg_id}", height=100)
                col_send, _ = st.columns([1, 6])
                with col_send:
                    if st.button("Send", key=f"send_{msg_id}"):
                        grp = get_group_by_name(group_name)
                        if not grp:
                            st.error("Group not found in DB.")
                        else:
                            group_id = grp["id"]
                            poster_id = user["id"]
                            message_text = f"@{sender_name} {edited}"
                            message_id = add_message(group_id, poster_id, message_text)

                            # Append to session_state for immediate chat display
                            history_key = f"history_{group_name}"
                            if history_key in st.session_state:
                                st.session_state[history_key].append({
                                    "id": message_id,
                                    "sender": user["full_name"],
                                    "timestamp": "Just now",
                                    "message": message_text,
                                    "flagged": False
                                })

                            # Mark flagged message handled
                            df.loc[df['id'] == msg_id, 'handled'] = "1"
                            df.to_csv(path, index=False)

                            st.success("Reply sent and flagged message marked handled.")
                            st.rerun()

    if updated:
        df.to_csv(path, index=False)
        st.success("Selected messages marked as handled.")
        st.rerun()
