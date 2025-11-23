import streamlit as st
from components.login_component import render_login
from components.chat_component import render_chat
from components.superuser_component import render_superuser_dashboard
from src.database import get_groups_for_user

# === GORGEOUS GLOBAL STYLING ===
st.set_page_config(page_title="Spare Parts - Sandvik", page_icon="💬", layout="centered")

st.markdown("""
<style>
    /* Main background & font */
    .stApp {
        font-family: 'Segoe UI', sans-serif;
    }
    
    /* Sidebar styling */
    .css-1d391kg {  /* Sidebar container */
        background: linear-gradient(to bottom, #1e3a8a, #1e40af);
        border-radius: 0 16px 16px 0;
        box-shadow: 4px 0 20px rgba(0,0,0,0.15);
    }
    
    /* User card in sidebar */
    .user-card {
        background: rgba(255,255,255,0.15);
        backdrop-filter: blur(10px);
        border: 1px solid rgba(255,255,255,0.2);
        border-radius: 16px;
        padding: 16px;
        margin: 20px 10px 10px;
        text-align: center;
        color: white;
        box-shadow: 0 8px 32px rgba(0,0,0,0.2);
    }
    .user-card b {
        font-size: 1.3em;
        display: block;
        margin-bottom: 6px;
    }
    .user-role {
        background: rgba(255,255,255,0.25);
        padding: 4px 12px;
        border-radius: 20px;
        font-size: 0.8em;
        font-weight: 600;
        display: inline-block;
        margin-top: 8px;
    }

    /* Custom buttons */
    .stButton > button {
        border-radius: 12px !important;
        font-weight: 600 !important;
        transition: all 0.3s ease !important;
    }
    .stButton > button:hover {
        transform: translateY(-2px);
        box-shadow: 0 8px 20px rgba(0,0,0,0.2) !important;
    }

    /* Radio buttons in sidebar */
    .stRadio > div {
        background: rgba(255,255,255,0.1);
        padding: 12px;
        border-radius: 12px;
        backdrop-filter: blur(5px);
    }
    .stRadio > div label {
        color: white !important;
        font-size: 1.1em !important;
        font-weight: 500;
    }

    /* Logout button - red accent */
    div[data-testid="stSidebar"] .stButton:nth-child(2) > button {
        background: #ef4444 !important;
        color: white !important;
        border: none !important;
    }

    /* Title polish */
    h1, h2, h3 {
        font-weight: 700 !important;
        color: white !important;
    }
</style>
""", unsafe_allow_html=True)

# Initialize session state
if "user" not in st.session_state:
    st.session_state.user = None
if "logged_in" not in st.session_state:
    st.session_state.logged_in = False
if "view" not in st.session_state:
    st.session_state.view = None

# Login
if not st.session_state.logged_in:
    render_login()
else:
    user = st.session_state.user

    # === BEAUTIFUL SIDEBAR USER CARD ===
    st.sidebar.markdown(f"""
    <div class="user-card">
        <b>{user['full_name']}</b>
        <div class="user-role">👤 {user['role'].title()}</div>
    </div>
    """, unsafe_allow_html=True)

    if st.sidebar.button("🚪 Logout", use_container_width=True):
        st.session_state.clear()
        st.rerun()

    if user["role"] == "super":
        incoming_view = st.session_state.pop("view", None)
        menu_options = ["Chat", "Dashboard"]

        if incoming_view:
            default_index = 0 if incoming_view == "chat" else 1
        else:
            default_index = 0

        selected_page = st.sidebar.radio(
            "Navigation",
            menu_options,
            index=default_index,
            horizontal=False
        )
        current_view = incoming_view or selected_page.lower()

        if current_view == "chat":
            render_chat(user)
        else:
            render_superuser_dashboard(user)
    else:
        # Normal user: only chat
        render_chat(user)