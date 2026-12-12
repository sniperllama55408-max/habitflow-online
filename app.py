
from datetime import date, timedelta

import pandas as pd
import plotly.express as px
import streamlit as st


# -------------------- APP CONFIGURATION --------------------

st.set_page_config(
    page_title="HabitFlow | Personal Habit Tracker",
    page_icon="✨",
    layout="wide",
)


st.markdown("""
<style>
    :root {
        color-scheme: light;
        --hf-ink: #292443;
        --hf-muted: #706b88;
        --hf-purple: #7658e9;
        --hf-blue: #438ee6;
        --hf-line: #e9e4f4;
    }
    html, body, [data-testid="stAppViewContainer"], .stApp,
    [data-testid="stMain"], [data-testid="stMainBlockContainer"] {
        background: transparent !important;
        color: var(--hf-ink) !important;
    }
    [data-testid="stAppViewContainer"] {
        background:
            radial-gradient(ellipse at 8% 5%, rgba(255, 199, 219, 0.60), transparent 34%),
            radial-gradient(ellipse at 92% 8%, rgba(177, 218, 255, 0.62), transparent 35%),
            radial-gradient(ellipse at 75% 95%, rgba(205, 192, 255, 0.54), transparent 38%),
            linear-gradient(135deg, #fff9f6 0%, #f5f2ff 52%, #eff8ff 100%) !important;
        min-height: 100vh;
    }
    [data-testid="stHeader"] { background: rgba(255,255,255,0.38) !important; }
    [data-testid="stSidebar"] {
        background: rgba(255,255,255,0.88) !important;
        border-right: 1px solid rgba(125,108,180,0.14);
    }
    .block-container { max-width: 1320px; padding-top: 2.2rem; padding-bottom: 3rem; }

    /* Responsive dashboard polish */
    [data-testid="stProgress"] > div > div {
        background: linear-gradient(90deg, #7658e9, #438ee6) !important;
        border-radius: 999px !important;
    }
    [data-testid="stProgress"] > div {
        background: rgba(118,88,233,0.12) !important;
        border-radius: 999px !important;
        min-height: 10px;
    }
    [data-testid="stMetric"] {
        transition: transform 160ms ease, box-shadow 160ms ease;
    }
    [data-testid="stMetric"]:hover {
        transform: translateY(-2px);
        box-shadow: 0 14px 34px rgba(75,65,125,0.12);
    }
    [data-testid="stDataFrame"] {
        border: 1px solid #e9e4f4;
        overflow: hidden;
    }
    [data-testid="stExpander"] summary {
        color: #51418f !important;
        font-weight: 650 !important;
    }
    [data-testid="stSidebar"] [data-testid="stMarkdownContainer"] h2 {
        color: #674bd2 !important;
        letter-spacing: -0.04em;
    }
    [data-testid="stSidebar"] [data-testid="stAlert"] {
        border: 1px solid #e7e1f7;
        background: #f8f6ff;
    }
    .hf-dashboard-welcome { min-width: 0; }
    .hf-dashboard-welcome > div:first-child { min-width: 0; }
    @media (max-width: 760px) {
        .hf-dashboard-welcome {
            align-items: flex-start;
            flex-direction: column;
            padding: 1.1rem 1.15rem;
            border-radius: 17px;
        }
        .hf-welcome-date { width: 100%; text-align: left; }
        [data-testid="stMetric"] { padding: 13px; border-radius: 14px; }
        [data-testid="stTabs"] [data-baseweb="tab-list"] { gap: 0.1rem; }
        [data-testid="stTabs"] button[role="tab"] {
            padding: 0.55rem 0.65rem;
            font-size: 0.86rem;
        }
    }
    .hf-dashboard-welcome {
        position: relative;
        overflow: hidden;
        display: flex;
        align-items: center;
        justify-content: space-between;
        gap: 1rem;
        margin: 0.6rem 0 1.6rem;
        padding: 1.35rem 1.6rem;
        border: 1px solid rgba(255,255,255,0.92);
        border-radius: 20px;
        background: linear-gradient(110deg, rgba(255,255,255,0.94), rgba(246,242,255,0.94) 58%, rgba(237,247,255,0.94));
        box-shadow: 0 12px 34px rgba(75,65,125,0.09);
    }
    .hf-dashboard-welcome h2 {
        margin: 0 0 0.25rem;
        color: #302a4b;
        font-size: clamp(1.25rem, 2.4vw, 1.8rem);
        letter-spacing: -0.045em;
    }
    .hf-dashboard-welcome p {
        margin: 0;
        color: #77718d;
        font-size: 0.94rem;
    }
    .hf-welcome-date {
        flex: 0 0 auto;
        padding: 0.65rem 0.9rem;
        border: 1px solid #e7e1f7;
        border-radius: 13px;
        background: rgba(255,255,255,0.78);
        color: #6552b8;
        font-weight: 700;
        text-align: center;
    }
    h1, h2, h3, h4, h5, p, label, [data-testid="stMarkdownContainer"] {
        color: #302a4b;
    }
    h1, h2, h3 { letter-spacing: -0.045em; }
    [data-testid="stCaptionContainer"] { color: #77718d !important; }

    /* Consistent soft-white surfaces for dashboard sections. */
    [data-testid="stVerticalBlockBorderWrapper"] {
        background: rgba(255,255,255,0.94) !important;
        border: 1px solid rgba(255,255,255,0.98) !important;
        border-radius: 19px !important;
        box-shadow: 0 10px 32px rgba(75,65,125,0.075) !important;
    }
    [data-testid="stMetric"] {
        background: rgba(255,255,255,0.94);
        border: 1px solid rgba(255,255,255,0.98);
        padding: 18px;
        border-radius: 18px;
        box-shadow: 0 10px 30px rgba(75,65,125,0.08);
    }
    [data-testid="stMetricLabel"], [data-testid="stMetricValue"],
    [data-testid="stMetricDelta"] { color: #302a4b !important; }

    [data-testid="stTabs"] [data-baseweb="tab-list"] {
        gap: 0.35rem;
        border-bottom: 1px solid #e8e3f2;
    }
    [data-testid="stTabs"] button[role="tab"] {
        color: #716b87 !important;
        font-weight: 700;
        border-radius: 12px 12px 0 0;
    }
    [data-testid="stTabs"] button[role="tab"][aria-selected="true"] {
        color: #674bd2 !important;
        background: rgba(255,255,255,0.82) !important;
    }

    /* Clear, consistent form controls. */
    [data-testid="stTextInput"] input, [data-testid="stNumberInput"] input,
    [data-testid="stDateInput"] input, [data-testid="stSelectbox"] div[data-baseweb="select"],
    [data-testid="stMultiSelect"] div[data-baseweb="select"] {
        background: #ffffff !important;
        color: #302a4b !important;
        border-color: #e2ddef !important;
        border-radius: 10px !important;
    }
    [data-testid="stTextInput"] label, [data-testid="stNumberInput"] label,
    [data-testid="stDateInput"] label, [data-testid="stSelectbox"] label {
        color: #45405e !important;
        font-weight: 600;
    }

    /* Primary actions use the HabitFlow purple-to-blue gradient. */
    [data-testid="stFormSubmitButton"] button,
    [data-testid="stButton"] button[kind="primary"] {
        color: #ffffff !important;
        background: linear-gradient(100deg, #7658e9, #438ee6) !important;
        border: 0 !important;
        border-radius: 11px !important;
        min-height: 42px;
        font-weight: 700 !important;
        box-shadow: 0 8px 20px rgba(104,86,219,0.18);
    }
    [data-testid="stFormSubmitButton"] button p,
    [data-testid="stFormSubmitButton"] button span,
    [data-testid="stButton"] button[kind="primary"] p,
    [data-testid="stButton"] button[kind="primary"] span {
        color: #ffffff !important;
    }
    [data-testid="stButton"] button, [data-testid="stDownloadButton"] button {
        border-radius: 11px;
        min-height: 42px;
        border: 1px solid #ded8f3;
        color: #51418f;
        background: rgba(255,255,255,0.94);
        font-weight: 650;
    }
    [data-testid="stButton"] button:hover, [data-testid="stDownloadButton"] button:hover {
        border-color: #9b88eb;
        color: #5d45c4;
        background: #f4f0ff;
    }
    [data-testid="stDataFrame"], [data-testid="stTable"] {
        background: rgba(255,255,255,0.9);
        border-radius: 14px;
    }
    [data-testid="stExpander"] {
        background: rgba(255,255,255,0.72);
        border: 1px solid var(--hf-line);
        border-radius: 13px;
    }
    [data-testid="stAlert"] { border-radius: 13px; }

    /* Refined interactive controls and keyboard accessibility. */
    [data-testid="stCheckbox"] label,
    [data-testid="stRadio"] label,
    [data-testid="stToggle"] label {
        color: #45405e !important;
    }
    [data-testid="stCheckbox"] [data-baseweb="checkbox"] > div,
    [data-testid="stRadio"] [data-baseweb="radio"] > div {
        border-color: #b9addf !important;
    }
    [data-testid="stSelectbox"] [data-baseweb="select"] > div,
    [data-testid="stMultiSelect"] [data-baseweb="select"] > div {
        min-height: 42px;
    }
    [data-testid="stPopover"] button,
    [data-testid="stDateInput"] button,
    [data-testid="stTimeInput"] button {
        color: #6552b8 !important;
    }
    [data-testid="stSlider"] [role="slider"] {
        box-shadow: 0 0 0 3px rgba(118,88,233,0.12);
    }
    button:focus-visible, input:focus-visible, textarea:focus-visible,
    [role="combobox"]:focus-visible, [role="slider"]:focus-visible {
        outline: 2px solid #8a70ed !important;
        outline-offset: 2px !important;
    }
    [data-testid="stButton"] button,
    [data-testid="stDownloadButton"] button,
    [data-testid="stFormSubmitButton"] button {
        transition: background 150ms ease, border-color 150ms ease,
                    box-shadow 150ms ease, transform 150ms ease;
    }
    [data-testid="stButton"] button:hover,
    [data-testid="stDownloadButton"] button:hover,
    [data-testid="stFormSubmitButton"] button:hover {
        transform: translateY(-1px);
        box-shadow: 0 9px 22px rgba(104,86,219,0.14);
    }
    [data-testid="stSidebar"] [data-testid="stButton"] button {
        width: 100%;
    }
    @media (prefers-reduced-motion: reduce) {
        *, *::before, *::after {
            scroll-behavior: auto !important;
            animation-duration: 0.01ms !important;
            animation-iteration-count: 1 !important;
            transition-duration: 0.01ms !important;
        }
    }

    hr { border-color: rgba(118,88,233,0.14); }
    @media (max-width: 760px) {
        .block-container { padding: 1.25rem 0.9rem 2rem 0.9rem; }
    }
</style>
""", unsafe_allow_html=True)


# -------------------- SUPABASE DATABASE --------------------

from auth import get_supabase_client, show_authentication

current_user = show_authentication()
if current_user is None:
    st.stop()

# The signed-in user's UUID is applied to every query. Supabase Row Level
# Security is an additional server-side protection for all four tables.
USER_ID = current_user["id"]
supabase = get_supabase_client()

st.sidebar.markdown("## ✨ HabitFlow")
st.sidebar.caption("Your personal progress space")
st.sidebar.success(f"Signed in as **{current_user['username']}**")
if st.sidebar.button("Log out"):
    st.session_state.pop("user", None)
    st.session_state.pop("supabase_access_token", None)
    st.session_state.pop("supabase_refresh_token", None)
    st.rerun()

def _rows(table, columns="*"):
    response = (
        supabase.table(table)
        .select(columns)
        .eq("user_id", USER_ID)
        .execute()
    )
    return response.data or []

def get_habits(active_only=True):
    rows = _rows("habits")
    if not rows:
        return pd.DataFrame(columns=["id", "user_id", "name", "category", "created_at", "active"])
    frame = pd.DataFrame(rows)
    if active_only:
        frame = frame[frame["active"].astype(bool)]
    return frame.sort_values("id").reset_index(drop=True)

def get_completions():
    rows = (
        supabase.table("completions")
        .select("habit_id,day")
        .eq("user_id", USER_ID)
        .eq("completed", True)
        .execute()
        .data
        or []
    )
    return pd.DataFrame(rows, columns=["habit_id", "day"])

def set_completion(habit_id, selected_day, completed):
    if completed:
        supabase.table("completions").upsert(
            {"user_id": USER_ID, "habit_id": int(habit_id),
             "day": selected_day.isoformat(), "completed": True},
            on_conflict="habit_id,day",
        ).execute()
    else:
        (supabase.table("completions").delete()
         .eq("user_id", USER_ID)
         .eq("habit_id", int(habit_id))
         .eq("day", selected_day.isoformat())
         .execute())

# -------------------- STREAK CALCULATIONS --------------------

def longest_streak(days):
    if not days:
        return 0

    best = 1
    run = 1

    for previous, current in zip(days, days[1:]):
        if (current - previous).days == 1:
            run += 1
        else:
            run = 1
        best = max(best, run)

    return best


def streak_stats(habit_id, completed_df):
    records = completed_df[
        completed_df["habit_id"] == habit_id
    ]["day"].tolist()

    days = sorted({
        date.fromisoformat(str(d)) for d in records
    })

    if not days:
        return 0, 0

    today = date.today()
    day_set = set(days)

    # Allow the current streak to continue until today.
    cursor = today if today in day_set else today - timedelta(days=1)
    current = 0

    while cursor in day_set:
        current += 1
        cursor -= timedelta(days=1)

    return current, longest_streak(days)


# -------------------- HEADER --------------------

st.title("✨ HabitFlow")
st.caption("Build better habits. Understand your patterns. Improve every day.")

today = date.today()

habits = get_habits()
completions = get_completions()

# A small personalized welcome panel at the top of the signed-in dashboard.
import html
today_key = date.today().isoformat()
today_done = (
    completions.loc[completions["day"] == today_key, "habit_id"].nunique()
    if not completions.empty else 0
)
active_count = len(habits)
welcome_name = html.escape(str(current_user.get("username") or "there"))
welcome_date = date.today().strftime("%A, %d %B %Y")
st.markdown(
    f"""
    <section class="hf-dashboard-welcome">
        <div>
            <h2>Welcome back, {welcome_name} ✨</h2>
            <p>{today_done} of {active_count} habits completed today. Small steps add up.</p>
        </div>
        <div class="hf-welcome-date">{welcome_date}</div>
    </section>
    """,
    unsafe_allow_html=True,
)

tab_today, tab_analytics, tab_manage, tab_backup = st.tabs([
    "☀️ Daily Tracker",
    "📊 Analytics",
    "⚙️ Manage Habits",
    "💾 Data & Backup",
])


# -------------------- DAILY TRACKER --------------------

with tab_today:
    st.subheader("Your daily check-in")

    selected_day = st.date_input(
        "Choose a date",
        value=today,
        max_value=today,
        key="tracking_date",
    )

    if habits.empty:
        st.info(
            "You haven't added any habits yet. "
            "Open Manage Habits to create your first one."
        )
    else:
        completed_ids = set(
            completions.loc[
                completions["day"] == selected_day.isoformat(),
                "habit_id",
            ].tolist()
        )

        total = len(habits)
        done_count = len(
            set(habits["id"].tolist()) & completed_ids
        )
        percent = round(100 * done_count / total) if total else 0

        m1, m2, m3 = st.columns(3)
        m1.metric("Completed", f"{done_count} / {total}")
        m2.metric("Daily progress", f"{percent}%")
        m3.metric("Remaining", total - done_count)

        st.progress(percent / 100)

        st.markdown("### Today's habits")

        for _, habit in habits.iterrows():
            habit_id = int(habit["id"])
            was_done = habit_id in completed_ids

            left, right = st.columns([5, 1])

            with left:
                checked = st.checkbox(
                    f"{habit['name']}  ·  {habit['category']}",
                    value=was_done,
                    key=f"habit_{habit_id}_{selected_day.isoformat()}",
                )

            with right:
                st.write("✅ Done" if checked else "○ Pending")

            if checked != was_done:
                set_completion(habit_id, selected_day, checked)
                st.rerun()

        if percent == 100:
            st.success("🎉 Amazing! Every habit is complete for this day.")
        elif percent >= 50:
            st.info("You're making progress. Keep going!")
        else:
            st.caption("Small steps count. Start with one habit.")

        st.markdown("### Your streaks")

        fresh_completions = get_completions()
        streak_cols = st.columns(min(len(habits), 3))

        for index, (_, habit) in enumerate(habits.iterrows()):
            current, record = streak_stats(
                int(habit["id"]), fresh_completions
            )
            with streak_cols[index % len(streak_cols)]:
                st.metric(
                    str(habit["name"]),
                    f"🔥 {current} day streak",
                    f"Best: {record} days",
                )


# -------------------- ANALYTICS --------------------

with tab_analytics:
    st.subheader("Your habit intelligence")

    habits = get_habits()
    completions = get_completions()

    if habits.empty:
        st.info("Add some habits and start tracking to unlock analytics.")
    else:
        period = st.selectbox(
            "Analysis period",
            ["Last 7 days", "Last 30 days", "Last 90 days"],
        )

        period_days = {
            "Last 7 days": 7,
            "Last 30 days": 30,
            "Last 90 days": 90,
        }[period]

        end_day = date.today()
        start_day = end_day - timedelta(days=period_days - 1)

        date_range = [
            start_day + timedelta(days=i)
            for i in range(period_days)
        ]

        completions["day"] = pd.to_datetime(
            completions["day"], errors="coerce"
        ).dt.date

        period_data = completions[
            (completions["day"] >= start_day)
            & (completions["day"] <= end_day)
        ].copy()

        # Only count currently active habits in the active-habit analytics.
        period_data = period_data[
            period_data["habit_id"].isin(habits["id"])
        ].copy()

        # A habit should only be measured from the day it was created.
        # Otherwise recently added habits appear unfairly unsuccessful.
        habit_created_on = {}
        for _, habit in habits.iterrows():
            created_value = pd.to_datetime(
                habit.get("created_at"), errors="coerce"
            )
            habit_created_on[int(habit["id"])] = (
                created_value.date()
                if not pd.isna(created_value)
                else date.today()
            )

        eligible_days_by_habit = {
            hid: sum(1 for d in date_range if created_on <= d)
            for hid, created_on in habit_created_on.items()
        }
        total_possible = sum(eligible_days_by_habit.values())
        total_done = len(period_data)
        overall = (
            round(100 * total_done / total_possible)
            if total_possible else 0
        )

        best_habit = "—"
        best_rate = 0
        rows = []

        for _, habit in habits.iterrows():
            hid = int(habit["id"])
            done_days = set(
                period_data.loc[
                    period_data["habit_id"] == hid, "day"
                ].tolist()
            )
            count = len(done_days)
            eligible_days = eligible_days_by_habit[hid]
            rate = round(100 * count / eligible_days) if eligible_days else 0

            rows.append({
                "Habit": habit["name"],
                "Category": habit["category"],
                "Completed days": count,
                "Eligible days": eligible_days,
                "Completion rate (%)": rate,
            })

            if rate > best_rate:
                best_rate = rate
                best_habit = str(habit["name"])

        a, b, c = st.columns(3)
        a.metric("Overall completion", f"{overall}%")
        b.metric("Completions recorded", total_done)
        c.metric("Top habit", best_habit)

        st.markdown("### 📈 Daily consistency")

        daily_counts = (
            period_data.groupby("day")["habit_id"]
            .nunique()
            .to_dict()
        )

        daily_df = pd.DataFrame({
            "Date": date_range,
            "Completed habits": [
                daily_counts.get(d, 0) for d in date_range
            ],
            "Eligible habits": [
                sum(1 for created_on in habit_created_on.values() if created_on <= d)
                for d in date_range
            ],
        })
        daily_df["Completion (%)"] = (
            daily_df.apply(
                lambda row: (
                    100 * row["Completed habits"] / row["Eligible habits"]
                    if row["Eligible habits"] else 0
                ),
                axis=1,
            )
        )

        fig = px.area(
            daily_df,
            x="Date",
            y="Completion (%)",
            markers=True,
            title="Daily completion trend",
        )
        fig.update_layout(
            template="plotly_white",
            paper_bgcolor="rgba(0,0,0,0)",
            plot_bgcolor="rgba(0,0,0,0)",
            yaxis_range=[0, 100],
        )
        st.plotly_chart(fig, use_container_width=True)

        st.markdown("### 🏆 Habit performance")

        performance_df = pd.DataFrame(rows).sort_values(
            "Completion rate (%)", ascending=True
        )

        fig2 = px.bar(
            performance_df,
            x="Completion rate (%)",
            y="Habit",
            color="Category",
            orientation="h",
            range_x=[0, 100],
            title="Which habits are you maintaining?",
        )
        fig2.update_layout(
            template="plotly_white",
            paper_bgcolor="rgba(0,0,0,0)",
            plot_bgcolor="rgba(0,0,0,0)",
        )
        st.plotly_chart(fig2, use_container_width=True)

        st.dataframe(
            performance_df,
            hide_index=True,
            use_container_width=True,
        )

        st.markdown("### 🗓️ Consistency heatmap")

        heat_rows = []

        for _, habit in habits.iterrows():
            hid = int(habit["id"])
            done_days = set(
                period_data.loc[
                    period_data["habit_id"] == hid, "day"
                ].tolist()
            )

            for d in date_range:
                created_on = habit_created_on[hid]
                heat_rows.append({
                    "Habit": habit["name"],
                    "Date": d,
                    # Blank means the habit did not exist yet.
                    "Completed": (
                        int(d in done_days) if d >= created_on else float("nan")
                    ),
                })

        heat_df = pd.DataFrame(heat_rows)

        heat_pivot = heat_df.pivot(
            index="Habit",
            columns="Date",
            values="Completed",
        )

        fig3 = px.imshow(
            heat_pivot,
            color_continuous_scale=["#e8e2f7", "#22b98a"],
            aspect="auto",
            title="Green = completed · Dark = not completed",
        )
        fig3.update_layout(
            template="plotly_white",
            paper_bgcolor="rgba(0,0,0,0)",
        )
        st.plotly_chart(fig3, use_container_width=True)

        # ---------------- MONTHLY CALENDAR ----------------

        st.markdown("### 🗓️ Monthly habit calendar")

        import calendar
        import plotly.graph_objects as go

        # Select any date in the month you want to inspect.
        month_choice = st.date_input(
            "Choose a month",
            value=date.today(),
            key="calendar_month_choice",
        )

        month_start = date(
            month_choice.year, month_choice.month, 1
        )
        days_in_month = calendar.monthrange(
            month_choice.year, month_choice.month
        )[1]

        month_days = [
            date(month_choice.year, month_choice.month, day)
            for day in range(1, days_in_month + 1)
        ]

        # Select which habit to inspect.
        habit_options = {
            str(row["name"]): int(row["id"])
            for _, row in habits.iterrows()
        }

        chosen_habit = st.selectbox(
            "Choose a habit",
            list(habit_options.keys()),
            key="calendar_habit_choice",
        )

        chosen_id = habit_options[chosen_habit]

        completed_days = set(
            completions.loc[
                completions["habit_id"] == chosen_id,
                "day",
            ].tolist()
        )

        # Columns are weeks; rows are weekdays.
        # Monday is the first row.
        weeks = calendar.monthcalendar(
            month_choice.year, month_choice.month
        )

        z_values = []
        day_labels = []

        for weekday in range(7):
            z_row = []
            label_row = []

            for week in weeks:
                day_num = week[weekday]

                if day_num == 0:
                    z_row.append(None)
                    label_row.append("")
                else:
                    this_day = date(
                        month_choice.year,
                        month_choice.month,
                        day_num,
                    )

                    if this_day in completed_days:
                        z_row.append(1)
                    elif this_day < date.today():
                        z_row.append(0)
                    else:
                        z_row.append(2)

                    label_row.append(str(day_num))

            z_values.append(z_row)
            day_labels.append(label_row)

        fig_calendar = go.Figure(
            data=go.Heatmap(
                z=z_values,
                x=[f"Week {i + 1}" for i in range(len(weeks))],
                y=["Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun"],
                text=day_labels,
                texttemplate="%{text}",
                textfont={"size": 16, "color": "white"},
                colorscale=[
                    [0.00, "#e7e2f1"],
                    [0.32, "#e7e2f1"],
                    [0.33, "#20b486"],
                    [0.65, "#20b486"],
                    [0.66, "#f5f2fb"],
                    [1.00, "#f5f2fb"],
                ],
                zmin=0,
                zmax=2,
                showscale=False,
                xgap=7,
                ygap=7,
                hoverongaps=False,
                hovertemplate=(
                    "%{y} · %{text}<extra></extra>"
                ),
            )
        )

        fig_calendar.update_layout(
            title=month_choice.strftime("%B %Y"),
            template="plotly_white",
            height=330,
            paper_bgcolor="rgba(0,0,0,0)",
            plot_bgcolor="rgba(0,0,0,0)",
            margin=dict(l=10, r=10, t=55, b=10),
            yaxis=dict(autorange="reversed"),
        )

        st.plotly_chart(
            fig_calendar,
            use_container_width=True,
        )

        habit_done_count = sum(
            1 for d in month_days if d in completed_days
        )

        past_days = sum(
            1 for d in month_days if d <= date.today()
        )

        month_rate = (
            round(100 * habit_done_count / past_days)
            if past_days else 0
        )

        cal_a, cal_b, cal_c = st.columns(3)

        cal_a.metric("Days completed", habit_done_count)
        cal_b.metric("Days elapsed", past_days)
        cal_c.metric("Completion rate", f"{month_rate}%")

        st.caption(
            "Green = completed · Grey = missed or uncompleted "
            "past day · Dark = future day"
        )
        # ---------------- SMARTER ANALYTICS ----------------

        st.markdown("### 🧠 Smart habit insights")

        # Calculate completion rates for the selected period.
        weekday_names = [
            "Monday", "Tuesday", "Wednesday", "Thursday",
            "Friday", "Saturday", "Sunday"
        ]

        completed_pairs = set(
            zip(period_data["habit_id"], period_data["day"])
        )

        weekday_rows = []

        for weekday_number, weekday_name in enumerate(weekday_names):
            matching_days = [
                d for d in date_range
                if d.weekday() == weekday_number
            ]

            possible = sum(
                1
                for hid, created_on in habit_created_on.items()
                for d in matching_days
                if created_on <= d
            )

            actual = sum(
                1 for hid, d in completed_pairs
                if d.weekday() == weekday_number
                and hid in habit_created_on
                and habit_created_on[hid] <= d
            )

            rate = round(100 * actual / possible) if possible else 0

            weekday_rows.append({
                "Day": weekday_name,
                "Completion rate (%)": rate,
                "Completed": actual,
                "Possible": possible,
            })

        weekday_df = pd.DataFrame(weekday_rows)

        # Weekday versus weekend analysis.
        weekday_dates = [d for d in date_range if d.weekday() < 5]
        weekend_dates = [d for d in date_range if d.weekday() >= 5]

        def group_completion_rate(days):
            possible = sum(
                1
                for created_on in habit_created_on.values()
                for d in days
                if created_on <= d
            )
            actual = sum(
                1 for hid, d in completed_pairs
                if d in days
                and hid in habit_created_on
                and habit_created_on[hid] <= d
            )
            return round(100 * actual / possible) if possible else 0

        weekday_rate = group_completion_rate(set(weekday_dates))
        weekend_rate = group_completion_rate(set(weekend_dates))

        insight_col1, insight_col2 = st.columns(2)

        with insight_col1:
            st.markdown("#### 📅 Weekdays vs weekends")

            comparison_df = pd.DataFrame({
                "Period": ["Weekdays", "Weekends"],
                "Completion rate (%)": [
                    weekday_rate, weekend_rate
                ],
            })

            comparison_fig = px.bar(
                comparison_df,
                x="Period",
                y="Completion rate (%)",
                color="Period",
                range_y=[0, 100],
                text="Completion rate (%)",
            )

            comparison_fig.update_layout(
                template="plotly_white",
                showlegend=False,
                paper_bgcolor="rgba(0,0,0,0)",
                plot_bgcolor="rgba(0,0,0,0)",
            )

            st.plotly_chart(
                comparison_fig,
                use_container_width=True,
            )

            if weekday_rate > weekend_rate:
                st.info(
                    f"You perform better on weekdays by "
                    f"{weekday_rate - weekend_rate} percentage points."
                )
            elif weekend_rate > weekday_rate:
                st.info(
                    f"You perform better on weekends by "
                    f"{weekend_rate - weekday_rate} percentage points."
                )
            else:
                st.info("Your weekday and weekend rates are equal.")

        with insight_col2:
            st.markdown("#### 🏆 Strongest days")

            weekday_fig = px.bar(
                weekday_df,
                x="Day",
                y="Completion rate (%)",
                range_y=[0, 100],
                color="Completion rate (%)",
                color_continuous_scale=["#e8e2f7", "#22b98a"],
            )

            weekday_fig.update_layout(
                template="plotly_white",
                coloraxis_showscale=False,
                paper_bgcolor="rgba(0,0,0,0)",
                plot_bgcolor="rgba(0,0,0,0)",
                xaxis_tickangle=-35,
            )

            st.plotly_chart(
                weekday_fig,
                use_container_width=True,
            )

            observed_days = weekday_df[weekday_df["Possible"] > 0]

            if not observed_days.empty:
                best_day = observed_days.sort_values(
                    ["Completion rate (%)", "Completed"],
                    ascending=False,
                ).iloc[0]

                st.success(
                    f"Your strongest day is **{best_day['Day']}** "
                    f"at {best_day['Completion rate (%)']}%."
                )

        st.divider()

        # Identify habits that need attention.
        st.markdown("#### 🎯 Habits that need attention")

        attention_df = performance_df.sort_values(
            "Completion rate (%)", ascending=True
        )

        weak_habits = attention_df[
            attention_df["Completion rate (%)"] < 70
        ]

        if weak_habits.empty:
            st.success(
                "All your habits are at or above 70% for this period. "
                "Keep maintaining your routine!"
            )
        else:
            for _, row in weak_habits.iterrows():
                st.warning(
                    f"**{row['Habit']}**: "
                    f"{row['Completion rate (%)']}% completion. "
                    "Try reducing the habit to a smaller, easier action."
                )

        # Compare the latest 7 days with the previous 7 days.
        st.markdown("#### 📈 Are you improving?")

        recent_end = date.today()
        recent_start = recent_end - timedelta(days=6)
        previous_end = recent_start - timedelta(days=1)
        previous_start = previous_end - timedelta(days=6)

        all_pairs = set(
            zip(completions["habit_id"], completions["day"])
        )

        # Parse creation dates once. Supabase may return a date or a
        # timestamp string depending on the column type.
        habit_created_on = {}
        for _, habit in habits.iterrows():
            created_value = pd.to_datetime(
                habit["created_at"], errors="coerce"
            )
            habit_created_on[int(habit["id"])] = (
                created_value.date()
                if not pd.isna(created_value)
                else date.today()
            )

        def calculate_window_rate(window_start, window_end):
            window_dates = [
                window_start + timedelta(days=i)
                for i in range((window_end - window_start).days + 1)
            ]

            # Only count habits that existed by each day.
            possible = sum(
                1
                for created_on in habit_created_on.values()
                for d in window_dates
                if created_on <= d
            )

            actual = sum(
                1
                for hid, d in all_pairs
                if window_start <= d <= window_end
                and hid in habit_created_on
                and habit_created_on[hid] <= d
            )

            return round(100 * actual / possible) if possible else 0

        recent_rate = calculate_window_rate(
            recent_start, recent_end
        )

        previous_rate = calculate_window_rate(
            previous_start, previous_end
        )

        change = recent_rate - previous_rate

        trend1, trend2, trend3 = st.columns(3)

        trend1.metric(
            "Latest 7 days",
            f"{recent_rate}%",
        )

        trend2.metric(
            "Previous 7 days",
            f"{previous_rate}%",
        )

        trend3.metric(
            "Change",
            f"{change:+d} percentage points",
        )

        if change > 0:
            st.success(
                "Your consistency is improving compared with the "
                "previous week. Keep going!"
            )
        elif change < 0:
            st.info(
                "Your consistency dipped compared with last week. "
                "Choose one small habit to focus on this week."
            )
        else:
            st.info(
                "Your consistency is stable. Try building on your "
                "existing routine."
            )

        st.caption(
            "Insights use recorded completions and the habits "
            "active in your tracker. Limited history can make "
            "early comparisons less meaningful."
        )

        # ---------------- ACHIEVEMENTS ----------------

        st.markdown("### 🏆 Your achievements")

        all_habits = get_habits()
        all_completions = get_completions()

        total_completions = len(all_completions)
        best_streak = 0

        for _, habit in all_habits.iterrows():
            current, record = streak_stats(
                int(habit["id"]), all_completions
            )
            best_streak = max(best_streak, record)

        badges = [
            ("🌱 First Steps", "Complete your first habit.",
             total_completions >= 1),
            ("🔥 Getting Consistent", "Reach a 3-day streak.",
             best_streak >= 3),
            ("⚡ One Week Strong", "Reach a 7-day streak.",
             best_streak >= 7),
            ("💯 Century Club", "Record 100 habit completions.",
             total_completions >= 100),
            ("🏅 Habit Champion", "Record 500 habit completions.",
             total_completions >= 500),
        ]

        unlocked = sum(1 for _, _, earned in badges if earned)

        st.progress(unlocked / len(badges))
        st.caption(
            f"{unlocked} of {len(badges)} achievements unlocked"
        )

        badge_columns = st.columns(3)

        for index, (name, description, earned) in enumerate(badges):
            with badge_columns[index % 3]:
                if earned:
                    st.success(f"**{name}**\n\n{description}")
                else:
                    st.info(
                        f"🔒 **Locked**\n\n"
                        f"{name}\n\n{description}"
                    )
        st.markdown("### 💡 Insights")

        rates = performance_df["Completion rate (%)"]

        if overall >= 80:
            st.success(
                "Excellent consistency! Your habits are becoming "
                "part of your routine."
            )
        elif overall >= 50:
            st.info(
                "You're building momentum. Focus on repeating habits "
                "rather than being perfect."
            )
        else:
            st.warning(
                "Your completion rate is low. Try focusing on one or "
                "two manageable habits first."
            )

        weakest = performance_df.iloc[0]
        if weakest["Completion rate (%)"] < 70:
            st.write(
                f"**Opportunity:** {weakest['Habit']} has a "
                f"{weakest['Completion rate (%)']}% completion rate. "
                "Consider making it easier to complete."
            )

        st.caption(
            "Analytics describe your recorded history, not your "
            "potential. Missed days are opportunities to learn."
        )


# -------------------- HABIT MANAGEMENT --------------------

with tab_manage:
    st.subheader("Create your routine")

    with st.form("add_habit_form", clear_on_submit=True):
        habit_name = st.text_input(
            "Habit name",
            placeholder="e.g. Read for 20 minutes",
        )

        category = st.selectbox(
            "Category",
            [
                "Health",
                "Fitness",
                "Learning",
                "Productivity",
                "Mindfulness",
                "Personal",
                "Other",
            ],
        )

        submitted = st.form_submit_button(
            "➕ Add habit",
            use_container_width=True,
        )

        if submitted:
            clean_name = habit_name.strip()

            if not clean_name:
                st.error("Please enter a habit name.")
            else:
                existing = (supabase.table("habits").select("id")
                            .eq("user_id", USER_ID).ilike("name", clean_name)
                            .execute().data or [])
                if existing:
                    st.error("That habit name already exists. Choose a different name.")
                else:
                    supabase.table("habits").insert({
                        "user_id": USER_ID, "name": clean_name,
                        "category": category, "created_at": date.today().isoformat(),
                        "active": True,
                    }).execute()
                    st.success(f"Added: {clean_name}")
                    st.rerun()

    st.divider()
    st.markdown("### Your active habits")

    habits = get_habits()

    if habits.empty:
        st.caption("Your routine is waiting for its first habit.")
    else:
        st.dataframe(
            habits[["name", "category", "created_at"]].rename(
                columns={
                    "name": "Habit",
                    "category": "Category",
                    "created_at": "Created",
                }
            ),
            hide_index=True,
            use_container_width=True,
        )

        options = {
            f"{row['name']} (ID {row['id']})": int(row["id"])
            for _, row in habits.iterrows()
        }

        selected_label = st.selectbox(
            "Choose a habit to archive",
            list(options.keys()),
        )

        if st.button("Archive selected habit", type="secondary"):
            (supabase.table("habits").update({"active": False})
             .eq("user_id", USER_ID).eq("id", options[selected_label]).execute())
            st.success("Habit archived. Its history is preserved.")
            st.rerun()

    archived = get_habits(active_only=False)
    archived = archived[archived["active"] == 0]

    if not archived.empty:
        st.markdown("### Archived habits")
        archived_options = {
            f"{row['name']} (ID {row['id']})": int(row["id"])
            for _, row in archived.iterrows()
        }

        restore_label = st.selectbox(
            "Choose a habit to restore",
            list(archived_options.keys()),
        )

        if st.button("Restore selected habit"):
            (supabase.table("habits").update({"active": True})
             .eq("user_id", USER_ID).eq("id", archived_options[restore_label]).execute())
            st.success("Habit restored.")
            st.rerun()

    st.divider()
    st.markdown("### 🎯 Weekly goals")

    current_habits = get_habits()

    if current_habits.empty:
        st.info("Add a habit before setting a weekly goal.")
    else:
        goal_options = {
            str(row["name"]): int(row["id"])
            for _, row in current_habits.iterrows()
        }

        goal_name = st.selectbox(
            "Choose a habit for your goal",
            list(goal_options.keys()),
            key="weekly_goal_habit",
        )

        goal_id = goal_options[goal_name]

        saved_goal_rows = (supabase.table("habit_goals")
                           .select("weekly_target").eq("user_id", USER_ID)
                           .eq("habit_id", goal_id).execute().data or [])
        current_target = saved_goal_rows[0]["weekly_target"] if saved_goal_rows else 3

        with st.form("weekly_goal_form"):
            weekly_target = st.number_input(
                "Target completions per week",
                min_value=1,
                max_value=7,
                value=int(current_target),
                step=1,
            )

            save_goal = st.form_submit_button("Save weekly goal")

            if save_goal:
                supabase.table("habit_goals").upsert({
                    "user_id": USER_ID, "habit_id": goal_id,
                    "weekly_target": int(weekly_target),
                }, on_conflict="habit_id").execute()

                st.success("Weekly goal saved!")
                st.rerun()

        st.markdown("#### Your current weekly goals")

        goal_rows = _rows("habit_goals")
        habit_lookup = {int(r["id"]): r["name"] for _, r in get_habits().iterrows()}
        saved_goals = pd.DataFrame([
            {"id": int(g["habit_id"]), "name": habit_lookup[int(g["habit_id"])],
             "weekly_target": g["weekly_target"]}
            for g in goal_rows if int(g["habit_id"]) in habit_lookup
        ], columns=["id", "name", "weekly_target"])

        week_start = date.today() - timedelta(
            days=date.today().weekday()
        )
        week_end = min(
            week_start + timedelta(days=6),
            date.today(),
        )

        completion_history = get_completions()
        completion_history["day"] = pd.to_datetime(
            completion_history["day"]
        ).dt.date

        for _, goal in saved_goals.iterrows():
            hid = int(goal["id"])
            target = int(goal["weekly_target"])

            count = completion_history[
                (completion_history["habit_id"] == hid)
                & (completion_history["day"] >= week_start)
                & (completion_history["day"] <= week_end)
            ]["day"].nunique()

            st.write(
                f"**{goal['name']}** — {count}/{target} this week"
            )
            st.progress(min(count / target, 1.0))

            if count >= target:
                st.success(f"🏆 Weekly goal achieved: {goal['name']}")

    st.divider()
    st.markdown("### 🔔 Habit reminders")
    st.caption(
        "Save the times you want to follow. These settings are stored in your "
        "account; automatic email or push notifications are not currently sent."
    )

    reminder_habits = get_habits()

    if reminder_habits.empty:
        st.info("Add a habit before configuring reminders.")
    else:
        reminder_options = {
            str(row["name"]): int(row["id"])
            for _, row in reminder_habits.iterrows()
        }

        reminder_name = st.selectbox(
            "Choose a habit",
            list(reminder_options.keys()),
            key="reminder_habit_choice",
        )

        reminder_id = reminder_options[reminder_name]

        saved_reminder_rows = (supabase.table("habit_reminders")
                               .select("reminder_time,enabled").eq("user_id", USER_ID)
                               .eq("habit_id", reminder_id).execute().data or [])
        saved_reminder = saved_reminder_rows[0] if saved_reminder_rows else None
        current_time = str(saved_reminder["reminder_time"])[:5] if saved_reminder else "09:00"
        currently_enabled = bool(saved_reminder["enabled"]) if saved_reminder else False

        with st.form("habit_reminder_form"):
            reminder_time = st.time_input(
                "Reminder time",
                value=__import__("datetime").time.fromisoformat(current_time),
            )

            reminder_enabled = st.checkbox(
                "Enable reminder",
                value=currently_enabled,
            )

            save_reminder = st.form_submit_button("Save reminder")

            if save_reminder:
                supabase.table("habit_reminders").upsert({
                    "user_id": USER_ID, "habit_id": reminder_id,
                    "reminder_time": reminder_time.strftime("%H:%M:%S"),
                    "enabled": bool(reminder_enabled),
                }, on_conflict="habit_id").execute()

                st.success("Reminder settings saved!")
                st.rerun()

        reminder_records = _rows("habit_reminders")
        active_habit_lookup = {int(r["id"]): r["name"] for _, r in get_habits().iterrows()}
        reminder_rows = pd.DataFrame([
            {"name": active_habit_lookup[int(r["habit_id"])],
             "reminder_time": str(r["reminder_time"])[:5], "enabled": r["enabled"]}
            for r in reminder_records if int(r["habit_id"]) in active_habit_lookup
        ], columns=["name", "reminder_time", "enabled"])

        if not reminder_rows.empty:
            st.markdown("#### Your reminder schedule")

            for _, reminder in reminder_rows.iterrows():
                status = "Enabled" if reminder["enabled"] else "Disabled"
                st.write(
                    f"{'🔔' if reminder['enabled'] else '🔕'} "
                    f"**{reminder['name']}** — "
                    f"{reminder['reminder_time']} · {status}"
                )


# -------------------- DATA & BACKUP --------------------

with tab_backup:
    st.subheader("💾 Your Data & Backup")
    st.write(
        "Download a copy of your own HabitFlow data. "
        "These downloads use the database belonging to your signed-in account."
    )

    # Load only this signed-in user's records for export.
    export_habits = pd.DataFrame(_rows("habits"))
    if export_habits.empty:
        export_habits = pd.DataFrame(columns=["id", "name", "category", "created_at", "active"])
    habit_names = {int(r["id"]): r["name"] for _, r in export_habits.iterrows()}
    completion_rows = _rows("completions")
    export_completions = pd.DataFrame([
        {"habit": habit_names[int(r["habit_id"])], "day": r["day"], "completed": r["completed"]}
        for r in completion_rows if int(r["habit_id"]) in habit_names
    ], columns=["habit", "day", "completed"]).sort_values("day", ascending=False) if completion_rows and habit_names else pd.DataFrame(columns=["habit", "day", "completed"])
    goal_rows = _rows("habit_goals")
    export_goals = pd.DataFrame([
        {"habit": habit_names[int(r["habit_id"])], "weekly_target": r["weekly_target"]}
        for r in goal_rows if int(r["habit_id"]) in habit_names
    ], columns=["habit", "weekly_target"]).sort_values("habit")
    reminder_rows_export = _rows("habit_reminders")
    export_reminders = pd.DataFrame([
        {"habit": habit_names[int(r["habit_id"])], "reminder_time": str(r["reminder_time"])[:5], "enabled": r["enabled"]}
        for r in reminder_rows_export if int(r["habit_id"]) in habit_names
    ], columns=["habit", "reminder_time", "enabled"]).sort_values("habit")

    st.markdown("### 📥 Export your data")
    st.caption("Download individual CSV files that you can open in Excel.")

    col1, col2 = st.columns(2)

    with col1:
        st.download_button(
            "Download habits",
            data=export_habits.to_csv(index=False).encode("utf-8-sig"),
            file_name="habitflow_habits.csv",
            mime="text/csv",
        )

        st.download_button(
            "Download completion history",
            data=export_completions.to_csv(index=False).encode("utf-8-sig"),
            file_name="habitflow_completions.csv",
            mime="text/csv",
        )

    with col2:
        st.download_button(
            "Download weekly goals",
            data=export_goals.to_csv(index=False).encode("utf-8-sig"),
            file_name="habitflow_goals.csv",
            mime="text/csv",
        )

        st.download_button(
            "Download reminder settings",
            data=export_reminders.to_csv(index=False).encode("utf-8-sig"),
            file_name="habitflow_reminders.csv",
            mime="text/csv",
        )

    st.divider()
    st.markdown("### 🗄️ Full database backup")
    st.warning(
        "This file contains your habit records and settings. "
        "Keep it private and do not share it publicly."
    )

    # In the hosted version, data lives in Supabase rather than a local .db file.
    # Offer the user's records as a JSON backup instead of a server database file.
    import json
    backup_payload = {
        "habits": export_habits.to_dict(orient="records"),
        "completions": export_completions.to_dict(orient="records"),
        "weekly_goals": export_goals.to_dict(orient="records"),
        "reminders": export_reminders.to_dict(orient="records"),
    }
    st.download_button(
        "Download complete backup (JSON)",
        data=json.dumps(backup_payload, indent=2, default=str).encode("utf-8"),
        file_name="habitflow_backup.json",
        mime="application/json",
    )

st.divider()
st.caption("HabitFlow · Your account data is securely stored in your online account.")
