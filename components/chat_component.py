import streamlit as st
from src.backend import process_message
from src.database import get_users_in_group, add_message, add_flag, get_messages_for_group, get_groups_for_user


def render_chat(user):
    """
    user: dict from session_state with keys: id, username, full_name, role
    """
    groups = get_groups_for_user(user["id"])
    if not groups:
        st.warning("No groups assigned to you.")
        return

    # Superuser: can select any group
    if user["role"] == "super":
        # Use current selected group from session or default to first
        default_group = st.session_state.get("selected_group", groups[0]["name"])
        selected_group = st.selectbox(
            "Select group",
            [g["name"] for g in groups],
            index=[g["name"] for g in groups].index(default_group)
        )
        # Save back to session
        st.session_state["selected_group"] = selected_group
    else:
        selected_group = groups[0]["name"]

    history_key = f"history_{selected_group}"

    # Get group_id
    group_users = get_users_in_group(selected_group)
    if not group_users:
        st.warning("Group not found.")
        return
    group_id = group_users[0]["group_id"]

    # Load messages once
    if history_key not in st.session_state:
        messages = get_messages_for_group(group_id)
        for m in messages:
            m["flagged"] = False
        st.session_state[history_key] = messages

    st.header(f"Group: {selected_group}")

    # === HIGHLIGHT LOGIC - FIXED & RELIABLE ===
    highlight_id = None
    if "highlight_message" in st.session_state:
        highlight_id = st.session_state.highlight_message
        # Remove it immediately after reading — it will be used this render only
        del st.session_state.highlight_message

#    print("text ",highlight_id)
#    print("m ",st.session_state[history_key])
    # === DISPLAY MESSAGES ===
    for m in st.session_state[history_key]:
        msg_id = m.get("message")
        #print(msg_id)
        #print("highlighted ",highlight_id)
        #print("msg id ", msg_id)
        # Determine style
        if highlight_id == msg_id:
            #print("no")
            style = """
                background-color: #FFF59D !important;
                padding: 14px;
                border-left: 6px solid #FBC02D;
                border-radius: 8px;
                margin: 12px 0;
                box-shadow: 0 4px 12px rgba(251, 192, 45, 0.3);
                animation: pulse 2s ease-out;
            """
            # Add unique identifier for scrolling
            message_html = f"""
            <div id="msg-{msg_id}" style='{style}'>
                <b>{m['sender']}</b>
                <small style="color: #666; opacity: 0.8;">{m['timestamp']}</small><br>
                {m['message']}
            </div>
            """
        else:
            bg = "#FFEEEE" if m.get("flagged") else "transparent"
            border = "4px solid #e74c3c" if m.get("flagged") else "none"
            style = f"background-color: {bg}; padding: 10px; border-left: {border}; border-radius: 6px; margin: 6px 0;"
            message_html = f"""
            <div style='{style}'>
                <b>{m['sender']}</b>
                <small style="color: #666;">{m['timestamp']}</small><br>
                {m['message']}
            </div>
            """

        st.markdown(message_html, unsafe_allow_html=True)

    # === AUTO-SCROLL TO HIGHLIGHTED MESSAGE ===
    if highlight_id:
        st.markdown(
            f"""
            <script>
            const target = parent.document.getElementById("msg-{highlight_id}");
            if (target) {{
                target.scrollIntoView({{ behavior: "smooth", block: "center" }});
                // Optional: add a pulsing animation
                target.style.animation = "pulse 2s ease-out";
            }}
            </script>
            <style>
            @keyframes pulse {{
                0% {{ box-shadow: 0 0 0 0 rgba(251, 192, 45, 0.7); }}
                70% {{ box-shadow: 0 0 0 10px rgba(251, 192, 45, 0); }}
                100% {{ box-shadow: 0 0 0 0 rgba(251, 192, 45, 0); }}
            }}
            </style>
            """,
            unsafe_allow_html=True
        )

    # === COMPOSER ===
    with st.form(key=f"compose_{selected_group}", clear_on_submit=True):
        text = st.text_input("Write a message", key=f"text_{selected_group}")
        submitted = st.form_submit_button("Send")
        if submitted and text:
            sender_name = user["full_name"]
            sender_id = user["id"]

            # Save to DB
            message_id = add_message(group_id, sender_id, text)

            # Process & flag
            result = process_message(selected_group, sender_name, text)

            if result.get("flagged") and result.get("matched_skus"):
                for sku_info in result["matched_skus"]:
                    add_flag(message_id, sku_info["sku"], sku_info["reason"])
                result["flagged"] = True
            else:
                result["flagged"] = False

            # Add to session for instant display
            new_msg = {
                "id": message_id,
                "sender": sender_name,
                "timestamp": "Just now",
                "message": text,
                "flagged": result["flagged"]
            }
            st.session_state[history_key].append(new_msg)

            st.rerun()