# HabitFlow ✨

A bright, multi-user habit tracker built with Streamlit and Supabase.

## Features

- Email and password registration and sign-in
- Separate habit data for each account
- Daily habit check-ins and current/best streaks
- Analytics, consistency charts, calendar, and progress insights
- Weekly completion goals
- Habit reminder-time preferences
- CSV exports and a complete JSON backup
- Responsive Aurora-inspired light theme

## Run locally

1. Install Python.
2. Clone this repository and open its folder in a terminal.
3. Install the dependencies:

   ```bash
   pip install -r requirements.txt
   ```

4. Create `.streamlit/secrets.toml` with your Supabase project details:

   ```toml
   SUPABASE_URL = "https://YOUR-PROJECT.supabase.co"
   SUPABASE_KEY = "YOUR_SUPABASE_PUBLISHABLE_OR_ANON_KEY"
   ```

5. Make sure the required HabitFlow tables and Row Level Security policies have been configured in Supabase.
6. Start the app:

   ```bash
   streamlit run app.py
   ```

Never commit `.streamlit/secrets.toml` or share your Supabase keys.

## Deploy

Deploy this repository through Streamlit Community Cloud and add the same two values (`SUPABASE_URL` and `SUPABASE_KEY`) in the app's Secrets settings. The app uses Supabase for online account and habit data.

## Reminder note

HabitFlow currently saves each habit's preferred reminder time and enabled/disabled setting. It does not yet send automatic email, browser, or push notifications.

## Backups and privacy

The export and backup tools include only the signed-in user's records. Keep downloaded backup files private because they contain personal habit history.
