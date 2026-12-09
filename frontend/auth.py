
import os
import hmac
import streamlit as st
from dotenv import load_dotenv

load_dotenv()

def require_staff_login():
    """Require a valid shared staff access token."""

    expected_token = os.getenv("STAFF_ACCESS_TOKEN")

    if not expected_token:
        st.error("Staff access token is not configured.")
        st.stop()

    if not st.session_state.get("staff_authenticated", False):
        st.title("Factory Simulation Dashboard")
        st.subheader("Staff Access")

        entered_token = st.text_input(
            "Enter staff access token",
            type="password",
            key="staff_token_input"
        )

        if st.button("Sign in", type="primary"):
            if hmac.compare_digest(entered_token, expected_token):
                st.session_state["staff_authenticated"] = True
                st.session_state.pop("staff_token_input", None)
                st.rerun()
            else:
                st.error("Invalid access token.")

        st.stop()

    if st.sidebar.button("Logout"):
        st.session_state["staff_authenticated"] = False
        st.session_state.pop("staff_token_input", None)
        st.rerun()
