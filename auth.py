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


def _render_auth_styles():
    """Apply styling only while the signed-out authentication screen is visible."""
    st.markdown(
        """
        <style>
        /* Keep the signed-out screen focused and comfortably narrow. */
        .block-container {
            max-width: 920px;
            padding-top: 3rem;
            padding-bottom: 3rem;
        }

        [data-testid="stAppViewContainer"] {
            background:
                radial-gradient(ellipse at 50% 0%, rgba(38, 93, 168, 0.20), transparent 48%),
                linear-gradient(180deg, #0b1220 0%, #101a2d 100%);
        }

        .hf-brand {
            text-align: center;
            margin: 0 auto 1.5rem auto;
        }
        .hf-mark {
            display: inline-flex;
            align-items: center;
            justify-content: center;
            width: 58px;
            height: 58px;
            border-radius: 18px;
            color: #ffffff;
            font-size: 27px;
            font-weight: 700;
            background: linear-gradient(135deg, #3978d5, #6b5ce7);
            box-shadow: 0 10px 30px rgba(55, 112, 210, 0.28);
            margin-bottom: 0.9rem;
        }
        .hf-brand h1 {
            color: #f4f7ff;
            font-size: clamp(2rem, 5vw, 2.65rem);
            line-height: 1.1;
            font-weight: 750;
            letter-spacing: -0.045em;
            margin: 0;
        }
        .hf-brand p {
            color: #aab8d0;
            font-size: 1rem;
            margin: 0.65rem 0 0 0;
        }

        [data-testid="stVerticalBlockBorderWrapper"] {
            background: rgba(18, 29, 49, 0.88);
            border: 1px solid rgba(151, 177, 218, 0.17);
            border-radius: 22px;
            box-shadow: 0 22px 70px rgba(0, 0, 0, 0.25);
            padding: 1.35rem 1.5rem 1.15rem 1.5rem;
        }

        [data-testid="stTabs"] [data-baseweb="tab-list"] {
            gap: 0.45rem;
            border-bottom: 1px solid rgba(151, 177, 218, 0.16);
        }
        [data-testid="stTabs"] button[role="tab"] {
            color: #aab8d0;
            border-radius: 10px 10px 0 0;
            padding: 0.7rem 1.15rem;
            font-weight: 650;
        }
        [data-testid="stTabs"] button[role="tab"][aria-selected="true"] {
            color: #ffffff;
            background: rgba(70, 119, 202, 0.16);
        }

        [data-testid="stTextInput"] label {
            color: #dce6f7;
            font-weight: 600;
        }
        [data-testid="stTextInput"] input {
            background: #0d1728;
            color: #f4f7ff;
            border: 1px solid #344763;
            border-radius: 10px;
            min-height: 2.85rem;
        }
        [data-testid="stTextInput"] input:focus {
            border-color: #6d9ff0;
            box-shadow: 0 0 0 1px #6d9ff0;
        }
        [data-testid="stTextInput"] input::placeholder {
            color: #8292ab;
        }

        [data-testid="stFormSubmitButton"] button {
            width: 100%;
            min-height: 2.9rem;
            border: 0;
            border-radius: 10px;
            color: #ffffff;
            font-weight: 700;
            background: linear-gradient(100deg, #3978d5, #625fe0);
            transition: filter 150ms ease, transform 150ms ease;
        }
        [data-testid="stFormSubmitButton"] button:hover {
            filter: brightness(1.12);
            transform: translateY(-1px);
        }

        [data-testid="stAlert"] {
            border-radius: 12px;
        }
        .hf-footnote {
            color: #8fa1bc;
            text-align: center;
            font-size: 0.82rem;
            margin: 1.2rem 0 0.2rem 0;
        }

        @media (max-width: 640px) {
            .block-container {
                padding: 1.5rem 1rem 2rem 1rem;
            }
            [data-testid="stVerticalBlockBorderWrapper"] {
                padding: 1rem 0.85rem;
                border-radius: 16px;
            }
        }
        </style>
        """,
        unsafe_allow_html=True,
    )


def show_authentication():
    if st.session_state.get("user"):
        return st.session_state["user"]

    _render_auth_styles()

    st.markdown(
        """
        <div class="hf-brand">
            <div class="hf-mark">H</div>
            <h1>HabitFlow</h1>
            <p>Build better habits, one day at a time.</p>
        </div>
        """,
        unsafe_allow_html=True,
    )

    left, center, right = st.columns([1, 1.65, 1])
    with center:
        with st.container(border=True):
            st.markdown("#### Welcome")
            st.caption("Create your account or sign in to continue.")

            register_tab, login_tab = st.tabs(["Create account", "Log in"])

            with register_tab:
                with st.form("register_form"):
                    new_username = st.text_input(
                        "Username",
                        help="3–30 letters, numbers, or underscores.",
                        placeholder="Choose a username",
                    )
                    new_email = st.text_input(
                        "Email address",
                        key="register_email",
                        placeholder="you@example.com",
                    )
                    new_password = st.text_input(
                        "Password",
                        type="password",
                        help="Use at least 12 characters.",
                        placeholder="At least 12 characters",
                    )
                    confirm_password = st.text_input(
                        "Confirm password",
                        type="password",
                        placeholder="Enter your password again",
                    )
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
                    email = st.text_input(
                        "Email address",
                        key="login_email",
                        placeholder="you@example.com",
                    )
                    password = st.text_input(
                        "Password",
                        type="password",
                        key="login_password",
                        placeholder="Enter your password",
                    )
                    login_clicked = st.form_submit_button("Log in")

                if login_clicked:
                    user = verify_user(email, password)
                    if user:
                        st.rerun()
                    else:
                        st.error(
                            "Login failed. Check your email and password, "
                            "and confirm your email if requested."
                        )

            st.markdown(
                '<p class="hf-footnote">Your habits. Your progress. Your flow.</p>',
                unsafe_allow_html=True,
            )

    return None
