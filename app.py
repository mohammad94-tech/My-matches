
import streamlit as st
from datetime import date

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

# Header
st.title("⚽ MY MATCHES")
st.caption("Your football world, in one place.")

st.divider()

# League selection
league = st.selectbox(
    "Select League",
    ["Premier League", "La Liga"]
)

# Navigation
tab1, tab2, tab3 = st.tabs([
    "📅 Matches",
    "🔜 Upcoming",
    "🏆 Standings"
])

with tab1:
    st.subheader("Today's Matches")
    st.info("Match data will appear here once API-Football is connected.")

with tab2:
    st.subheader("Upcoming Matches")
    st.info("Upcoming fixtures will appear here.")

with tab3:
    st.subheader(f"{league} Standings")
    st.info("League standings will appear here.")

st.divider()

st.caption(
    f"My Matches | {date.today().strftime('%d %B %Y')} | Data connection pending"
)
