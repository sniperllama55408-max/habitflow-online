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
    """Apply the bright HabitFlow theme to the complete signed-out page."""
    st.markdown(
        """
        <style>
        /* Full-page Aurora theme */
        :root {
            color-scheme: light;
            --hf-ink: #252044;
            --hf-muted: #706b88;
            --hf-purple: #7557e8;
            --hf-blue: #4b8fe8;
        }

        html, body, [data-testid="stAppViewContainer"], .stApp,
        [data-testid="stMain"], [data-testid="stMainBlockContainer"] {
            background: transparent !important;
        }

        [data-testid="stAppViewContainer"] {
            background:
                radial-gradient(ellipse at 12% 12%, rgba(255, 190, 216, 0.72), transparent 34%),
                radial-gradient(ellipse at 88% 18%, rgba(165, 211, 255, 0.78), transparent 36%),
                radial-gradient(ellipse at 72% 88%, rgba(198, 181, 255, 0.72), transparent 38%),
                linear-gradient(135deg, #fff7f4 0%, #f4f1ff 48%, #eef8ff 100%) !important;
            min-height: 100vh;
        }

        [data-testid="stHeader"] {
            background: rgba(255, 255, 255, 0.20) !important;
        }

        .block-container {
            max-width: 1160px;
            padding: 3.2rem 2rem 3.5rem 2rem;
        }

        /* Two-column welcome area */
        .hf-hero {
            padding: 2.2rem 1.8rem 2rem 0.2rem;
            color: var(--hf-ink);
        }
        .hf-brandline {
            display: flex;
            align-items: center;
            gap: 0.85rem;
            margin-bottom: 2.5rem;
        }
        .hf-mark {
            display: inline-flex;
            align-items: center;
            justify-content: center;
            width: 54px;
            height: 54px;
            flex: 0 0 54px;
            border-radius: 17px;
            color: #fff;
            font-size: 26px;
            font-weight: 800;
            background: linear-gradient(135deg, #7658ec, #4a91ed);
            box-shadow: 0 12px 28px rgba(105, 91, 225, 0.28);
        }
        .hf-brandname {
            color: #29234a;
            font-size: 1.45rem;
            font-weight: 800;
            letter-spacing: -0.045em;
        }
        .hf-eyebrow {
            display: inline-block;
            padding: 0.42rem 0.8rem;
            border: 1px solid rgba(117, 87, 232, 0.18);
            border-radius: 999px;
            color: #684fce;
            background: rgba(255,255,255,0.58);
            font-size: 0.82rem;
            font-weight: 700;
            letter-spacing: 0.02em;
            margin-bottom: 1.15rem;
        }
        .hf-hero h1 {
            color: #29234a;
            font-size: clamp(2.35rem, 5vw, 3.65rem);
            line-height: 1.06;
            font-weight: 820;
            letter-spacing: -0.06em;
            margin: 0 0 1rem 0;
        }
        .hf-hero h1 span {
            background: linear-gradient(100deg, #7557e8 10%, #398edc 90%);
            -webkit-background-clip: text;
            background-clip: text;
            color: transparent;
        }
        .hf-hero-copy {
            max-width: 440px;
            color: #68627f;
            font-size: 1.06rem;
            line-height: 1.75;
            margin-bottom: 1.8rem;
        }
        .hf-feature {
            display: flex;
            align-items: center;
            gap: 0.75rem;
            color: #494463;
            font-size: 0.96rem;
            font-weight: 600;
            margin: 0.85rem 0;
        }
        .hf-feature-icon {
            display: inline-flex;
            align-items: center;
            justify-content: center;
            width: 31px;
            height: 31px;
            border-radius: 10px;
            background: rgba(255,255,255,0.78);
            box-shadow: 0 4px 14px rgba(72, 61, 130, 0.08);
        }

        /* Registration / login panel */
        /* The auth panel is a bordered Streamlit container. Force both
           its outer shell and inner layout layers to remain opaque white. */
        [data-testid="stVerticalBlockBorderWrapper"] {
            background: #ffffff !important;
            background-color: #ffffff !important;
            background-image: none !important;
            border: 1px solid #ffffff !important;
            border-radius: 25px !important;
            box-shadow: 0 24px 75px rgba(79, 67, 139, 0.16) !important;
            padding: 1.6rem 1.65rem 1.3rem 1.65rem !important;
            backdrop-filter: none !important;
            opacity: 1 !important;
            isolation: isolate !important;
        }
        [data-testid="stVerticalBlockBorderWrapper"] > div,
        [data-testid="stVerticalBlockBorderWrapper"] > div > div,
        [data-testid="stVerticalBlockBorderWrapper"] [data-testid="stVerticalBlock"] {
            background: #ffffff !important;
            background-color: #ffffff !important;
            background-image: none !important;
            opacity: 1 !important;
        }
        [data-testid="stVerticalBlockBorderWrapper"] h3,
        [data-testid="stVerticalBlockBorderWrapper"] h4 {
            color: #29234a !important;
            letter-spacing: -0.035em;
        }
        [data-testid="stVerticalBlockBorderWrapper"] [data-testid="stCaptionContainer"] {
            color: #77718d !important;
        }

        /* Precisely target the authentication card that contains the tabs.
           :has() avoids styling unrelated bordered containers elsewhere. */
        [data-testid="stVerticalBlockBorderWrapper"]:has([data-testid="stTabs"]),
        [data-testid="stVerticalBlockBorderWrapper"]:has([data-testid="stTabs"]) > div,
        [data-testid="stVerticalBlockBorderWrapper"]:has([data-testid="stTabs"]) > div > div,
        [data-testid="stVerticalBlockBorderWrapper"]:has([data-testid="stTabs"]) [data-testid="stVerticalBlock"] {
            background: #ffffff !important;
            background-color: #ffffff !important;
            background-image: none !important;
            opacity: 1 !important;
        }
        [data-testid="stVerticalBlockBorderWrapper"]:has([data-testid="stTabs"]) {
            border: 1px solid #ffffff !important;
            border-radius: 25px !important;
            box-shadow: 0 24px 75px rgba(79, 67, 139, 0.16) !important;
        }
        /* Stable, unique class assigned to the authentication container. */
        .st-key-hf-auth-card,
        .st-key-hf-auth-card > div,
        .st-key-hf-auth-card [data-testid="stVerticalBlock"] {
            background: #ffffff !important;
            background-color: #ffffff !important;
            background-image: none !important;
            opacity: 1 !important;
        }
        .st-key-hf-auth-card {
            border: 1px solid #ffffff !important;
            border-radius: 25px !important;
            box-shadow: 0 24px 75px rgba(79, 67, 139, 0.16) !important;
            padding: 1.6rem 1.65rem 1.3rem 1.65rem !important;
            isolation: isolate !important;
        }

        /* Keep the form itself visually seamless inside the white card. */
        [data-testid="stForm"] {
            background: transparent !important;
            border: 0 !important;
            box-shadow: none !important;
            padding: 0 !important;
        }
        [data-testid="stForm"] [data-testid="stVerticalBlock"] {
            gap: 0.8rem;
        }

        [data-testid="stTabs"] [data-baseweb="tab-list"] {
            gap: 0.5rem;
            border-bottom: 1px solid #ece9f5;
        }
        [data-testid="stTabs"] button[role="tab"] {
            color: #77718d !important;
            border-radius: 11px 11px 0 0;
            padding: 0.72rem 1rem;
            font-weight: 700;
        }
        [data-testid="stTabs"] button[role="tab"][aria-selected="true"] {
            color: #674bd2 !important;
            background: #f2efff !important;
        }
        [data-testid="stTabs"] [data-baseweb="tab-highlight"] {
            background: linear-gradient(90deg, #7958e9, #4b91e8) !important;
        }

        [data-testid="stTextInput"] label {
            color: #45405e !important;
            font-weight: 650 !important;
        }
        [data-testid="stTextInput"] input {
            background: #fbfaff !important;
            color: #292443 !important;
            border: 1px solid #e4e0f0 !important;
            border-radius: 11px !important;
            min-height: 2.9rem;
        }
        [data-testid="stTextInput"] input:focus {
            border-color: #8a70ed !important;
            box-shadow: 0 0 0 1px #8a70ed !important;
        }
        [data-testid="stTextInput"] input::placeholder {
            color: #aaa4bd !important;
        }

        [data-testid="stFormSubmitButton"] button {
            width: 100%;
            min-height: 3rem;
            border: 0 !important;
            border-radius: 12px !important;
            color: #ffffff !important;
            font-weight: 750 !important;
            background: linear-gradient(100deg, #7658e9, #438ee6) !important;
            box-shadow: 0 10px 22px rgba(104, 86, 219, 0.23);
            transition: filter 150ms ease, transform 150ms ease;
        }
        [data-testid="stFormSubmitButton"] button:hover {
            filter: brightness(1.06);
            transform: translateY(-1px);
        }
        [data-testid="stFormSubmitButton"] button,
        [data-testid="stFormSubmitButton"] button p,
        [data-testid="stFormSubmitButton"] button span {
            color: #ffffff !important;
        }
        /* Password field trailing control: override the input root as well as the eye button. */
        [data-testid="stTextInput"] [class*="stTextInputRootElement"],
        [data-testid="stTextInput"] [class*="stTextInputRootElement"] > *,
        [data-testid="stTextInput"] [class*="stTextInputRootElement"] button,
        [data-testid="stTextInput"] [class*="stTextInputRootElement"] button > * {
            background: #f0edff !important;
            background-color: #f0edff !important;
            background-image: none !important;
            color: #6552b8 !important;
            border-color: #e4defa !important;
            box-shadow: none !important;
        }
        [data-testid="stTextInput"] [class*="stTextInputRootElement"] button svg,
        [data-testid="stTextInput"] [class*="stTextInputRootElement"] button svg path {
            color: #6552b8 !important;
            stroke: #6552b8 !important;
            fill: none !important;
        }
        /* Streamlit's password visibility control uses nested BaseWeb
           elements; style the button and its inner surface to avoid dark blocks. */
        [data-testid="stTextInput"] button,
        [data-testid="stTextInput"] button:hover,
        [data-testid="stTextInput"] button:focus,
        [data-testid="stTextInput"] button:active,
        [data-testid="stTextInput"] [data-baseweb="input"] button,
        [data-testid="stTextInput"] [data-baseweb="input"] button > div,
        [data-testid="stTextInput"] [data-baseweb="input"] > div:last-child,
        [data-testid="stTextInput"] [data-baseweb="button"],
        [data-testid="stTextInput"] [data-baseweb="button"] > div {
            color: #6552b8 !important;
            background: #f0edff !important;
            background-color: #f0edff !important;
            background-image: none !important;
            border: 1px solid #e4defa !important;
            border-left: 1px solid #e4defa !important;
            border-radius: 0 10px 10px 0 !important;
            box-shadow: none !important;
            opacity: 1 !important;
        }
        [data-testid="stTextInput"] button svg,
        [data-testid="stTextInput"] button svg path {
            color: #6552b8 !important;
            stroke: #6552b8 !important;
            fill: none !important;
        }
        [data-testid="stTextInput"] button:focus-visible {
            outline: 2px solid #8a70ed !important;
            outline-offset: 2px !important;
        }
        /* Explicitly reset Streamlit/BaseWeb icon-button defaults. */
        [data-testid="stTextInput"]:has(input[type="password"]) button {
            appearance: none !important;
            -webkit-appearance: none !important;
            color: #6552b8 !important;
            background: #f0edff !important;
            background-color: #f0edff !important;
            border: 1px solid #e4defa !important;
            border-radius: 0 10px 10px 0 !important;
            box-shadow: none !important;
        }
        [data-testid="stTextInput"]:has(input[type="password"]) button > *,
        [data-testid="stTextInput"]:has(input[type="password"]) button::before,
        [data-testid="stTextInput"]:has(input[type="password"]) button::after {
            color: #6552b8 !important;
            background: #f0edff !important;
            background-color: #f0edff !important;
            box-shadow: none !important;
        }
        [data-testid="stTextInput"]:has(input[type="password"]) button svg,
        [data-testid="stTextInput"]:has(input[type="password"]) button svg path {
            color: #6552b8 !important;
            stroke: #6552b8 !important;
            fill: none !important;
        }
        /* Fallback for Streamlit versions that paint the password eye on a nested wrapper. */
        [data-testid="stTextInput"]:has(input[type="password"]) [data-baseweb="input"],
        [data-testid="stTextInput"]:has(input[type="password"]) [data-baseweb="input"] *,
        [data-testid="stTextInput"]:has(input[type="password"]) [data-baseweb="input"] *::before,
        [data-testid="stTextInput"]:has(input[type="password"]) [data-baseweb="input"] *::after {
            background-color: #f0edff !important;
            background-image: none !important;
            box-shadow: none !important;
        }
        [data-testid="stTextInput"]:has(input[type="password"]) [data-baseweb="input"] input {
            background-color: #fbfaff !important;
        }
        /* BaseWeb places the visibility control in a trailing input adornment.
           Style that complete adornment, not only the button element. */
        [data-testid="stTextInput"]:has(input[type="password"]) [data-baseweb="input"] > div:last-child,
        [data-testid="stTextInput"]:has(input[type="password"]) [data-baseweb="input"] > div:last-child *,
        [data-testid="stTextInput"]:has(input[type="password"]) [data-baseweb="input"] > div:last-child button,
        [data-testid="stTextInput"]:has(input[type="password"]) [data-baseweb="input"] > div:last-child button > * {
            background: #f0edff !important;
            background-color: #f0edff !important;
            background-image: none !important;
            color: #6552b8 !important;
            border-color: #e4defa !important;
            box-shadow: none !important;
        }
        /* Keep Streamlit messages readable in the light Aurora theme. */
        [data-testid="stAlert"] {
            background: #fff1f4 !important;
            background-color: #fff1f4 !important;
            border: 1px solid #f4cbd5 !important;
            border-left: 4px solid #d95b78 !important;
            border-radius: 12px !important;
            color: #76283d !important;
            box-shadow: 0 5px 16px rgba(115, 40, 61, 0.07) !important;
        }
        [data-testid="stAlert"] *,
        [data-testid="stAlert"] p,
        [data-testid="stAlert"] span,
        [data-testid="stAlert"] div {
            color: #76283d !important;
            background: transparent !important;
            background-color: transparent !important;
            background-image: none !important;
            opacity: 1 !important;
        }
        [data-testid="stAlert"] > div,
        [data-testid="stAlert"] [data-baseweb="notification"],
        [data-testid="stAlert"] [role="alert"] {
            background: #fff1f4 !important;
            background-color: #fff1f4 !important;
            color: #76283d !important;
        }
        [data-testid="stAlert"] svg {
            color: #bd4565 !important;
            fill: #bd4565 !important;
        }
        /* Direct styling for Streamlit's password visibility control. */
        [data-testid="stPasswordVisibilityButton"],
        [data-testid="stPasswordVisibilityButton"]:hover,
        [data-testid="stPasswordVisibilityButton"]:focus,
        [data-testid="stPasswordVisibilityButton"]:active {
            color: #6552b8 !important;
            background: #f0edff !important;
            background-color: #f0edff !important;
            border: 1px solid #e4defa !important;
            box-shadow: none !important;
        }
        [data-testid="stPasswordVisibilityButton"] svg,
        [data-testid="stPasswordVisibilityButton"] svg path {
            color: #6552b8 !important;
            stroke: #6552b8 !important;
        }
        [data-testid="stPasswordVisibilityButton"]:focus-visible {
            outline: 2px solid #8a70ed !important;
            outline-offset: 2px !important;
        }

        /* Fix the exact BaseWeb password-eye surface identified in DevTools. */
        [data-testid="stTextInput"]:has(input[type="password"]) .st-emotion-cache-iata9j,
        [data-testid="stTextInput"]:has(input[type="password"]) .st-emotion-cache-iata9j:hover,
        [data-testid="stTextInput"]:has(input[type="password"]) .st-emotion-cache-iata9j:focus,
        [data-testid="stTextInput"]:has(input[type="password"]) .st-emotion-cache-iata9j:active {
            background: #f0edff !important;
            background-color: #f0edff !important;
            background-image: none !important;
            border-color: #e4defa !important;
            color: #6552b8 !important;
            box-shadow: none !important;
        }

        /* Exact DevTools class on the password visibility surface. */
        .st-emotion-cache-iata9j,
        .st-emotion-cache-iata9j:hover,
        .st-emotion-cache-iata9j:focus,
        .st-emotion-cache-iata9j:active {
            background: #f0edff !important;
            background-color: #f0edff !important;
            background-image: none !important;
            border-color: #e4defa !important;
            color: #6552b8 !important;
            box-shadow: none !important;
        }

        .hf-footnote {
            color: #8b849f !important;
            text-align: center;
            font-size: 0.82rem;
            margin: 1.1rem 0 0.2rem 0;
        }

        /* Dashboard light-theme foundations, also applied after login */
        @media (max-width: 760px) {
            .block-container { padding: 1.5rem 1rem 2rem 1rem; }
            .hf-hero { padding: 0.5rem 0 1rem 0; }
            .hf-brandline { margin-bottom: 1.3rem; }
            .hf-hero h1 { font-size: 2.35rem; }
            [data-testid="stVerticalBlockBorderWrapper"] {
                padding: 1rem 0.9rem !important;
                border-radius: 18px !important;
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

    left, right = st.columns([1.08, 0.92], gap="large")

    with left:
        st.markdown(
            """
            <div class="hf-hero">
                <div class="hf-brandline">
                    <div class="hf-mark">H</div>
                    <div class="hf-brandname">HabitFlow</div>
                </div>
                <div class="hf-eyebrow">A LITTLE BETTER, EVERY DAY ✨</div>
                <h1>Make your habits<br><span>flow naturally.</span></h1>
                <div class="hf-hero-copy">
                    Turn small daily actions into meaningful progress.
                    Build your routine, celebrate your streaks and see
                    how far you have come.
                </div>
                <div class="hf-feature"><span class="hf-feature-icon">✓</span> Track your daily habits with ease</div>
                <div class="hf-feature"><span class="hf-feature-icon">↗</span> Discover your progress and patterns</div>
                <div class="hf-feature"><span class="hf-feature-icon">✦</span> Keep your momentum going</div>
            </div>
            """,
            unsafe_allow_html=True,
        )

    with right:
        with st.container(border=True, key="hf-auth-card"):
            st.markdown("### Welcome to HabitFlow")
            st.caption("Create your free account or sign in to continue.")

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
