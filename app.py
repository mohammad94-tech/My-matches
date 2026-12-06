
import streamlit as st
import requests
from datetime import datetime, timedelta
from zoneinfo import ZoneInfo

st.set_page_config(
    page_title="My Matches",
    page_icon="⚽",
    layout="wide"
)

# Design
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
    padding: 18px;
    border-radius: 12px;
    margin: 10px 0;
    border: 1px solid #303d52;
}
</style>
""", unsafe_allow_html=True)

API_URL = "https://api.api-ninjas.com/v1"
JORDAN_TZ = ZoneInfo("Asia/Amman")

LEAGUES = {
    "Premier League": ("epl", "Europe/London"),
    "La Liga": ("laliga", "Europe/Madrid")
}

# API connection
@st.cache_data(ttl=900)
def api_request(endpoint, params, api_key):
    response = requests.get(
        f"{API_URL}/{endpoint}",
        headers={"X-Api-Key": api_key},
        params=params,
        timeout=20
    )

    response.raise_for_status()
    data = response.json()

    if not isinstance(data, list):
        raise ValueError(str(data))

    return data


# Display matches
def show_matches(matches):
    if not matches:
        st.info("No matches found for this period.")
        return

    for match in matches:
        home = match["home_team"]["name"]
        away = match["away_team"]["name"]

        home_score = match.get("home_score")
        away_score = match.get("away_score")

        if home_score is None or away_score is None:
            score = "VS"
        else:
            score = f"{home_score} - {away_score}"

        status = match.get("status", "scheduled").replace("_", " ").upper()

        kickoff = datetime.fromisoformat(
            match["start_time"].replace("Z", "+00:00")
        ).astimezone(JORDAN_TZ)

        st.markdown(
            f"""
            <div class="match-card">
                <div style="text-align:center; color:#9caac0;">
                    {kickoff.strftime("%d %B | %H:%M")}
                </div>
                <div style="display:flex; justify-content:space-around;
                            align-items:center; padding:15px 0;">
                    <div style="text-align:center; width:35%;">
                        <b>{home}</b>
                    </div>
                    <div style="text-align:center; width:30%;">
                        <h2>{score}</h2>
                    </div>
                    <div style="text-align:center; width:35%;">
                        <b>{away}</b>
                    </div>
                </div>
                <div style="text-align:center; color:#9caac0;">
                    {status}
                </div>
            </div>
            """,
            unsafe_allow_html=True
        )


# Header
st.title("⚽ MY MATCHES")
st.caption("Your football world, in one place.")
st.divider()

# League selection
league_name = st.selectbox(
    "Select League",
    list(LEAGUES.keys())
)

league_code, league_timezone = LEAGUES[league_name]

league_today = datetime.now(
    ZoneInfo(league_timezone)
).date()

season = league_today.year if league_today.month >= 7 else league_today.year - 1

tab1, tab2, tab3 = st.tabs([
    "📅 Matches",
    "🔜 Upcoming",
    "🏆 Standings"
])

# API key
try:
    api_key = st.secrets["API_NINJAS_KEY"]
except (KeyError, FileNotFoundError):
    api_key = None

if not api_key:
    st.error("API key not found. Check Streamlit Secrets.")

else:
    try:
        with tab1:
            st.subheader("Today's Matches")

            with st.spinner("Loading today's matches..."):
                matches = api_request(
                    "soccermatches",
                    {
                        "league": league_code,
                        "date": league_today.isoformat()
                    },
                    api_key
                )

            show_matches(matches)

        with tab2:
            st.subheader("Upcoming Matches")

            upcoming = []

            with st.spinner("Loading upcoming matches..."):
                for day in range(1, 8):
                    match_date = league_today + timedelta(days=day)

                    daily_matches = api_request(
                        "soccermatches",
                        {
                            "league": league_code,
                            "date": match_date.isoformat()
                        },
                        api_key
                    )

                    upcoming.extend(daily_matches)

            show_matches(upcoming)

        with tab3:
            st.subheader(f"{league_name} Standings")

            with st.spinner("Loading league table..."):
                standings = api_request(
                    "soccerstandings",
                    {
                        "league": league_code,
                        "season": season
                    },
                    api_key
                )

            if standings:
                table = []

                for team in standings:
                    table.append({
                        "Position": team.get("league_rank"),
                        "Team": team["team"]["name"],
                        "Played": team.get("games_played"),
                        "W": team.get("wins"),
                        "D": team.get("draws"),
                        "L": team.get("losses"),
                        "GD": team.get("goal_difference"),
                        "Points": team.get("points")
                    })

                st.dataframe(
                    table,
                    use_container_width=True,
                    hide_index=True
                )
            else:
                st.info("No standings available.")

    except requests.exceptions.HTTPError as e:
        st.error(f"API Error: {e}")
        st.caption("Check your API key and account access.")

    except requests.exceptions.RequestException as e:
        st.error(f"Connection Error: {e}")

    except Exception as e:
        st.error(f"Something went wrong: {e}")

st.divider()

st.caption(
    f"My Matches | Season {season}-{season + 1} | API Ninjas"
)

                
