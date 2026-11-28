"""Supabase email authentication for HabitFlow."""

import streamlit as st
from supabase import create_client


def get_supabase_client():
    """Create a client for this Streamlit session and restore its auth session."""
    url = st.secrets.get("SUPABASE_URL", "")
    key = st.secrets.get("SUPABASE_KEY", "")
    if not url or not key:
        st.error(
            "Supabase settings are missing. Add SUPABASE_URL and SUPABASE_KEY "
            "to .streamlit/secrets.toml locally and to your hosting secrets."
        )
        st.stop()

    client = create_client(url, key)
    access_token = st.session_state.get("supabase_access_token")
    refresh_token = st.session_state.get("supabase_refresh_token")
    if access_token and refresh_token:
        try:
            client.auth.set_session(access_token, refresh_token)
            # Supabase may refresh tokens while restoring a session; keep the newest pair.
            restored = client.auth.get_session()
            if restored:
                st.session_state["supabase_access_token"] = restored.access_token
                st.session_state["supabase_refresh_token"] = restored.refresh_token
        except Exception:
            # Require a fresh login if the saved session cannot be restored.
            st.session_state.pop("user", None)
            st.session_state.pop("supabase_access_token", None)
            st.session_state.pop("supabase_refresh_token", None)
            st.rerun()
    return client


def _user_record(user):
    metadata = getattr(user, "user_metadata", None) or {}
    return {
        "id": str(user.id),
        "username": metadata.get("username") or (getattr(user, "email", "") or "user").split("@")[0],
        "email": getattr(user, "email", "") or "",
    }


def _store_session(session):
    if not session or not getattr(session, "user", None):
        return False
    st.session_state["user"] = _user_record(session.user)
    st.session_state["supabase_access_token"] = session.access_token
    st.session_state["supabase_refresh_token"] = session.refresh_token
    return True


def register_user(username, email, password):
    username = username.strip()
    email = email.strip().lower()

    if len(username) < 3 or len(username) > 30:
        return False, "Username must be 3–30 characters long."
    if not username.replace("_", "").isalnum():
        return False, "Use only letters, numbers, and underscores in usernames."
    if not email or "@" not in email or email.startswith("@") or email.endswith("@"):
        return False, "Enter a valid email address."
    if len(password) < 12:
        return False, "Password must be at least 12 characters long."

    try:
        client = get_supabase_client()
        response = client.auth.sign_up({
            "email": email,
            "password": password,
            "options": {"data": {"username": username}},
        })
        user = getattr(response, "user", None)
        session = getattr(response, "session", None)
        if not user:
            return False, "Supabase did not create the account. Check the email and try again."
        if session:
            _store_session(session)
            return True, "Account created successfully. You are now signed in."
        return True, "Account created. Check your email for the confirmation link, then log in."
    except Exception as exc:
        message = str(exc)
        lowered = message.lower()
        if "already registered" in lowered or "already exists" in lowered:
            return False, "An account may already exist for that email address. Try logging in."
        if "username" in lowered and ("duplicate" in lowered or "unique" in lowered):
            return False, "That username may already be in use. Choose another."
        return False, f"Registration failed: {message}"


def verify_user(email, password):
    email = email.strip().lower()
    try:
        client = get_supabase_client()
        response = client.auth.sign_in_with_password({"email": email, "password": password})
        session = getattr(response, "session", None)
        if _store_session(session):
            return st.session_state["user"]
    except Exception:
        return None
    return None


def show_authentication():
    if st.session_state.get("user"):
        return st.session_state["user"]

    st.title("HabitFlow")
    st.caption("Create an account or sign in to your habit tracker.")
    register_tab, login_tab = st.tabs(["Register", "Log in"])

    with register_tab:
        with st.form("register_form"):
            new_username = st.text_input("Username", help="3–30 letters, numbers, or underscores.")
            new_email = st.text_input("Email address", key="register_email")
            new_password = st.text_input("Password", type="password", help="Use at least 12 characters.")
            confirm_password = st.text_input("Confirm password", type="password")
            register_clicked = st.form_submit_button("Create account")

        if register_clicked:
            if new_password != confirm_password:
                st.error("The passwords do not match.")
            else:
                ok, message = register_user(new_username, new_email, new_password)
                if ok:
                    st.success(message)
                    if st.session_state.get("user"):
                        st.rerun()
                else:
                    st.error(message)

    with login_tab:
        with st.form("login_form"):
            email = st.text_input("Email address", key="login_email")
            password = st.text_input("Password", type="password", key="login_password")
            login_clicked = st.form_submit_button("Log in")

        if login_clicked:
            user = verify_user(email, password)
            if user:
                st.rerun()
            else:
                st.error("Login failed. Check your email and password, and confirm your email if requested.")

    return None
