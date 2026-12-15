import pandas as pd
import streamlit as st
import plotly.express as px

# -----------------------------
# Load datasets
# -----------------------------
st.set_page_config(
    page_title="Olympic Analysis Dashboard",
    page_icon="🏅",
    layout="wide"
)
athlete = pd.read_csv("data/athlete_events.csv")
regions = pd.read_csv("data/noc_regions.csv")

# -----------------------------
# Data Cleaning
# -----------------------------
athlete = athlete.drop_duplicates()
athlete = athlete.merge(regions, on="NOC", how="left")
athlete["Medal"] = athlete["Medal"].fillna("No Medal")
athlete = athlete.drop(columns=["notes"])
# -----------------------------
# Sidebar
# -----------------------------
# -----------------------------
# Sidebar Filters
# -----------------------------
st.sidebar.title("Filters")

# Year filter
years = sorted(athlete["Year"].unique())
selected_year = st.sidebar.selectbox(
    "Select Year",
    ["All"] + list(years)
)

# Country filter
countries = sorted(athlete["region"].dropna().unique())
selected_country = st.sidebar.selectbox(
    "Select Country",
    ["All"] + list(countries)
)

# Sport filter
sports = sorted(athlete["Sport"].unique())
selected_sport = st.sidebar.selectbox(
    "Select Sport",
    ["All"] + list(sports)
)
st.sidebar.markdown("---")
st.sidebar.subheader("📌 About")

st.sidebar.info("""
🏅 **Olympic Analytics Dashboard**

An interactive dashboard for exploring Olympic history through data visualizations.

### Built with:
- Python
- Streamlit
- Pandas
- Plotly
""")
# -----------------------------
# Filter medal winners
# -----------------------------
# -----------------------------
# Apply Filters
# -----------------------------
filtered_data = athlete.copy()

if selected_year != "All":
    filtered_data = filtered_data[filtered_data["Year"] == selected_year]

if selected_country != "All":
    filtered_data = filtered_data[
        filtered_data["region"] == selected_country
    ]

if selected_sport != "All":
    filtered_data = filtered_data[
        filtered_data["Sport"] == selected_sport
    ]
# Medal winners only
medals = filtered_data[filtered_data["Medal"] != "No Medal"]
total_athletes = filtered_data["Name"].nunique()
total_countries = filtered_data["region"].nunique()
total_sports = filtered_data["Sport"].nunique()
total_medals = medals.shape[0]

# -----------------------------
# Count medals by country
# -----------------------------
country_medals = (
    medals.groupby("region")["Medal"]
    .count()
    .sort_values(ascending=False)
    .head(10)
    .reset_index()
)

country_medals.columns = ["Country", "Total Medals"]
# -----------------------------
# Count medals by sport
# -----------------------------
sport_medals = (
    medals.groupby("Sport")["Medal"]
    .count()
    .sort_values(ascending=False)
    .head(10)
    .reset_index()
)

sport_medals.columns = ["Sport", "Total Medals"]
# -----------------------------
# Medal Trend by Year
# -----------------------------
medal_trend = (
    medals.groupby("Year")["Medal"]
    .count()
    .reset_index()
)

medal_trend.columns = ["Year", "Total Medals"]
# -----------------------------
# Medal Distribution
# -----------------------------
medal_distribution = (
    medals.groupby("Medal")
    .size()
    .reset_index(name="Count")
)

# Remove "No Medal" if present
medal_distribution = medal_distribution[
    medal_distribution["Medal"] != "No Medal"
]
# -----------------------------
# Gender Participation
# -----------------------------
gender_data = (
    filtered_data.groupby("Sex")["Name"]
    .nunique()
    .reset_index()
)

gender_data.columns = ["Gender", "Athletes"]

# Replace M and F with full names
gender_data["Gender"] = gender_data["Gender"].replace({
    "M": "Male",
    "F": "Female"
})
# -----------------------------
# Top Participating Countries
# -----------------------------
participation = (
    filtered_data.groupby("region")["Name"]
    .nunique()
    .sort_values(ascending=False)
    .head(10)
    .reset_index()
)

participation.columns = ["Country", "Athletes"]
# -----------------------------
# Athlete Participation Trend
# -----------------------------
participation_trend = (
    filtered_data.groupby("Year")["Name"]
    .nunique()
    .reset_index()
)

participation_trend.columns = ["Year", "Athletes"]
# -----------------------------
# Streamlit Dashboard
# -----------------------------

st.title("🏅 Olympic Analysis Dashboard")
st.markdown("""
### 📊 Explore Olympic history through interactive visualizations.

Use the filters in the sidebar to analyze athletes, medals, sports, and countries across different Olympic Games.
""")
# Create four columns
col1, col2, col3, col4 = st.columns(4)

with col1:
    st.metric("🏃 Total Athletes", total_athletes)

with col2:
    st.metric("🌍 Total Countries", total_countries)

with col3:
    st.metric("🏅 Total Sports", total_sports)

with col4:
    st.metric("🥇 Total Medals", total_medals)


# -----------------------------
# Country & Sports Charts
# -----------------------------
col1, col2 = st.columns(2)

with col1:
    st.subheader("🌍 Top 10 Countries by Medals")

    if country_medals.empty:
        st.warning("No data available.")
    else:
        fig = px.bar(
           country_medals,
           x="Country",
           y="Total Medals",
           title="Top 10 Countries by Medals",
           color="Total Medals",
           template="plotly_white"
        )
        fig.update_xaxes(tickangle=-90)
        st.plotly_chart(fig, use_container_width=True)

with col2:
    st.subheader("🏅 Top 10 Sports")

    if sport_medals.empty:
        st.warning("No data available.")
    else:
        fig2 = px.bar(
            sport_medals,
            x="Sport",
            y="Total Medals",
            title="Top Sports",
            template="plotly_white"
        )
        fig2.update_xaxes(tickangle=-90)
        st.plotly_chart(fig2, use_container_width=True)
    # -----------------------------
col3, col4 = st.columns(2)

with col3:
    st.subheader("📈 Medal Trend")

    if medal_trend.empty:
        st.warning("No data available.")
    else:
        fig3 = px.line(
            medal_trend,
            x="Year",
            y="Total Medals",
            markers=True,
            template="plotly_white"
        )
        st.plotly_chart(fig3, use_container_width=True)

with col4:
    st.subheader("🥇 Medal Distribution")

    if medal_distribution.empty:
        st.warning("No data available.")
    else:
        fig4 = px.pie(
            medal_distribution,
            names="Medal",
            values="Count",
            hole=0.4,
            template="plotly_white"
        )
        st.plotly_chart(fig4, use_container_width=True)
# Gender Participation Chart
# -----------------------------
st.subheader("👨‍🦱 Gender Participation")

if gender_data.empty:
    st.warning("⚠️ No gender data available for the selected filters.")
else:
    fig5 = px.bar(
        gender_data,
        x="Gender",
        y="Athletes",
        color="Gender",
        text="Athletes",
        title="Male vs Female Athletes",
        template="plotly_white"
    )

    st.plotly_chart(fig5, use_container_width=True)
    # -----------------------------
# Participation Chart
# -----------------------------
st.subheader("🌍 Top 10 Participating Countries")

if participation.empty:
    st.warning("⚠️ No participation data available.")
else:
    fig6 = px.bar(
        participation,
        x="Country",
        y="Athletes",
        color="Athletes",
        text="Athletes",
        title="Top 10 Participating Countries",
        template="plotly_white"
    )

    st.plotly_chart(fig6, use_container_width=True)
    # -----------------------------
# Athlete Participation Trend Chart
# -----------------------------
st.subheader("📈 Athlete Participation Trend")

if participation_trend.empty:
    st.warning("⚠️ No participation trend data available.")
else:
    fig7 = px.line(
        participation_trend,
        x="Year",
        y="Athletes",
        title="Athlete Participation Over the Years",
        markers=True,
        template="plotly_white"
    )

    st.plotly_chart(fig7, use_container_width=True)
    # -----------------------------
# Dataset Preview
# -----------------------------
st.subheader("📋 Filtered Dataset Preview")

st.dataframe(filtered_data.head(20))
# -----------------------------
# Download Filtered Data
# -----------------------------
csv = filtered_data.to_csv(index=False).encode("utf-8")

st.download_button(
    label="📥 Download Filtered Data",
    data=csv,
    file_name="filtered_olympic_data.csv",
    mime="text/csv"
)
st.markdown("---")
st.markdown(
    "<center><b>Olympic Analysis Dashboard</b><br>"
    "Developed using Python, Streamlit, Pandas & Plotly</center>",
    unsafe_allow_html=True
)
