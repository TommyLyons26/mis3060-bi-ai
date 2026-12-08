"""Entry point for the Wildcat Capital app.

Run from the hw08 folder:  streamlit run streamlit_app.py

This file sets the page config, loads the data once, draws the shared
sidebar filters, filters the data in ONE place, and hands over to the
pages in app_pages/ with st.navigation.
"""

import streamlit as st

from wildcat.data import load_tables, build_monthly, client_snapshots

st.set_page_config(page_title="Wildcat Capital KPIs", layout="wide")


@st.cache_data
def load_data():
    """Read the CSVs once and build the monthly and client tables; cached so pages never re-read the raw facts."""
    tables = load_tables()
    return build_monthly(tables), client_snapshots(tables)


def describe(selected, all_options):
    """'All' if every option is selected, 'None' if none, otherwise a comma-separated list."""
    if not selected:
        return "None"
    if len(selected) == len(all_options):
        return "All"
    return ", ".join(selected)


monthly, clients = load_data()

# --- Shared sidebar filters (keys store each choice in st.session_state) ---
all_years = sorted(int(y) for y in monthly["year"].unique())
all_tiers = sorted(monthly["client_tier"].unique())
all_regions = sorted(monthly["region"].unique())

st.sidebar.header("Filters")
year = st.sidebar.selectbox("Year", all_years, index=len(all_years) - 1, key="year")
tiers = st.sidebar.multiselect("Client tier", all_tiers, default=all_tiers, key="tiers")
regions = st.sidebar.multiselect("Region", all_regions, default=all_regions, key="regions")

# --- Apply the filters: the ONE place where filtering happens ---
filtered = monthly[monthly["client_tier"].isin(tiers) & monthly["region"].isin(regions)]
filtered_clients = clients[clients["client_tier"].isin(tiers) & clients["region"].isin(regions)]

# Shared with every page.
st.session_state["filtered"] = filtered
st.session_state["filtered_clients"] = filtered_clients
st.session_state["filter_caption"] = (
    f"Year: {year}  ·  Client tier: {describe(tiers, all_tiers)}  ·  "
    f"Region: {describe(regions, all_regions)}"
)

# --- Pages ---
pages = st.navigation([
    st.Page("app_pages/growth_overview.py", title="Growth Overview", icon=":material/trending_up:", default=True),
    st.Page("app_pages/advisor_explorer.py", title="Advisor Explorer", icon=":material/badge:"),
    st.Page("app_pages/client_explorer.py", title="Client Explorer", icon=":material/person_search:"),
    st.Page("app_pages/about.py", title="About", icon=":material/info:"),
])
pages.run()
