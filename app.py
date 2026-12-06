
import streamlit as st
import requests
from datetime import date, datetime, timedelta
from zoneinfo import ZoneInfo

# Page settings
st.set_page_config(
    page_title="My Matches",
    page_icon="⚽",
    layout="wide"
)

# Custom design
st.markdown("""
<style>
.stApp {
    background-color: #101522;
    color: white;
}
h1, h2, h3, p {
    color: white;
}
.match-card {
    background-color: #1c2638;
    padding: 20px;
    border-radius: 12px;
    margin: 12px 0;
    border: 1px solid #303d52;
}
.subtitle {
    color: #9caac0;
}
</style>
""", unsafe_allow_html=True)

# API settings
API_URL = "https://v3.football.api-sports.io/fixtures"
TIMEZONE = "Asia/Amman"

LEAGUES = {
    "Premier League": 39,
    "La Liga": 140
}

today = datetime.now(ZoneInfo(TIMEZONE)).date()
season = today.year if today.month >= 7 else today.year - 1

# Fetch matches
@st.cache_data(ttl=60)
def get_matches(api_key, league_id, season, date_from, date_to):
    headers = {
        "x-apisports-key": api_key
    }

    params = {
        "league": league_id,
        "season": season,
        "from": date_from,
        "to": date_to,
        "timezone": TIMEZONE
    }

    response = requests.get(
        API_URL,
        headers=headers,
        params=params,
        timeout=20
    )

    response.raise_for_status()
    data = response.json()

    if data.get("errors"):
        raise ValueError(str(data["errors"]))

    return data.get("response", [])

# Display matches
def show_matches(matches):
    if not matches:
        st.info("No matches found for this period.")
        return

    for match in matches:
        fixture = match["fixture"]
        teams = match["teams"]
        goals = match["goals"]
        status = fixture["status"]

        kickoff = datetime.fromisoformat(
            fixture["date"].replace("Z", "+00:00")
        ).astimezone(ZoneInfo(TIMEZONE))

        st.markdown('<div class="match-card">', unsafe_allow_html=True)

        col1, col2, col3 = st.columns([4, 2, 4])

        with col1:
            st.image(teams["home"]["logo"], width=45)
            st.write(f"**{teams['home']['name']}**")

        with col2:
            if goals["home"] is not None:
                st.markdown(
                    f"<h2 style='text-align:center'>"
                    f"{goals['home']} - {goals['away']}</h2>",
                    unsafe_allow_html=True
                )
            else:
                st.markdown(
                    "<h3 style='text-align:center'>VS</h3>",
                    unsafe_allow_html=True
                )

            st.caption(status["long"])
            st.caption(kickoff.strftime("%H:%M"))

        with col3:
            st.image(teams["away"]["logo"], width=45)
            st.write(f"**{teams['away']['name']}**")

        st.markdown("</div>", unsafe_allow_html=True)
        st.divider()

# Header
st.title("⚽ MY MATCHES")
st.caption("Your football world, in one place.")
st.divider()

# League selection
league = st.selectbox(
    "Select League",
    list(LEAGUES.keys())
)

league_id = LEAGUES[league]

# Navigation
tab1, tab2, tab3 = st.tabs([
    "📅 Matches",
    "🔜 Upcoming",
    "🏆 Standings"
])

# Read API key securely
try:
    api_key = st.secrets["API_FOOTBALL_KEY"]
except (KeyError, FileNotFoundError):
    api_key = None

if not api_key:
    st.error("API key not found. Please check Streamlit Secrets.")

else:
    try:
        with st.spinner("Loading football matches..."):

            all_matches = get_matches(
                api_key,
                league_id,
                season,
                today.strftime("%Y-%m-%d"),
                (today + timedelta(days=7)).strftime("%Y-%m-%d")
            )

        today_matches = [
            m for m in all_matches
            if m["fixture"]["date"].startswith(today.strftime("%Y-%m-%d"))
        ]

        upcoming_matches = [
            m for m in all_matches
            if (today + timedelta(days=1)).strftime("%Y-%m-%d")
            <= m["fixture"]["date"][:10]
            <= (today + timedelta(days=7)).strftime("%Y-%m-%d")
        ]

        with tab1:
            st.subheader("Today's Matches")
            show_matches(today_matches)

        with tab2:
            st.subheader("Upcoming Matches")
            show_matches(upcoming_matches)

        with tab3:
            st.subheader(f"{league} Standings")
            st.info("Standings will be connected in the next step.")

    except requests.exceptions.HTTPError as e:
        st.error(f"API HTTP Error: {e}")

    except requests.exceptions.RequestException as e:
        st.error(f"Connection Error: {e}")

    except Exception as e:
        st.error(f"Something went wrong: {e}")

st.divider()
st.caption(
    f"My Matches | {today.strftime('%d %B %Y')} | API-Football"
)

