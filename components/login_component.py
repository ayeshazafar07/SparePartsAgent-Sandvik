# components/login_component.py
import streamlit as st
from src.auth import verify_password
from src.database import get_user_by_username

def render_login():
    st.markdown("""
    <style>
        .login-container {
        }
        .logo-container {
            text-align: center;
            margin-bottom: 30px;
        }
        .sandvik-logo {
            width: 180px;
            height: auto;
            margin-bottom: 15px;
        }
        .login-title {
            font-size: 28px;
            font-weight: 700;
            color: #1e293b;
            margin: 0 0 8px 0;
            text-align: center;
        }
        .login-subtitle {
            color: #64748b;
            font-size: 15px;
            text-align: center;
            margin-bottom: 30px;
        }
        .stTextInput > div > div > input {
            border-radius: 14px;
            padding: 16px 18px;
            border: 2px solid #e2e8f0;
            font-size: 16px;
        }
        .stTextInput > div > div > input:focus {
            border-color: #005eb8;
            box-shadow: 0 0 0 5px rgba(0, 94, 184, 0.15);
        }
        .stButton > button {
            width: 100%;
            height: 56px;
            border-radius: 14px;
            font-size: 17px;
            font-weight: 600;
            background: #005eb8;
            color: white;
            border: none;
            margin-top: 10px;
        }
        .stButton > button:hover {
            background: #004494;
            transform: translateY(-2px);
            box-shadow: 0 12px 30px rgba(0, 94, 184, 0.3);
        }
    </style>
    """, unsafe_allow_html=True)

    # Center the card
    col1, col2, col3 = st.columns([1, 2, 1])
    with col2:
        st.markdown('<div class="login-container">', unsafe_allow_html=True)

        # Logo + Title
        st.markdown("""
        <div class="logo-container">
            <h1 class="login-title">SANDVIK</h1>
            <h2 class="login-title">Spare Parts Portal</h2>
            <p class="login-subtitle">Secure access for authorized personnel only</p>
        </div>
        """, unsafe_allow_html=True)

        username = st.text_input("Username", placeholder="Enter your username")
        password = st.text_input("Password", type="password", placeholder="Enter your password")
        login_btn = st.button("Login to Portal")

        if login_btn:
            if username and password:
                user = get_user_by_username(username)
                if user and verify_password(password, user["password_hash"]):
                    st.session_state["user"] = {
                        "id": user["id"],
                        "username": user["username"],
                        "full_name": user["full_name"],
                        "role": user["role"]
                    }
                    st.session_state["logged_in"] = True
                    st.success("Login successful! Welcome back.")
                    st.rerun()
                else:
                    st.error("Invalid credentials. Please try again.")
            else:
                st.warning("Please enter both username and password.")

        st.markdown('</div>', unsafe_allow_html=True)

    # Footer
    st.markdown("""
    <div style="text-align:center; margin-top: 60px; color: #94a3b8; font-size: 14px;">
        © 2025 Sandvik Group • Internal Spare Parts System • All rights reserved
    </div>
    """, unsafe_allow_html=True)