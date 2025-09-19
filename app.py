# app.py

import streamlit as st
import pandas as pd
import numpy as np
import json
from dotenv import load_dotenv
from typing import Dict, Any, List

from config import Config
from app.core.fpl_data_client import FPLDataClient
from app.services.ai_fpl_agent import EnhancedFPLAgent
from app.ui.welcome import show_welcome_section
from app.core.data_processor import process_and_merge_data
from app.ui.team_display import create_team_summary_metrics, display_formatted_table, display_team_with_photos

st.set_page_config(page_title=Config.PAGE_TITLE, page_icon=Config.PAGE_ICON, layout=Config.LAYOUT)
Config.validate()
load_dotenv()

@st.cache_data(ttl=300)
def load_fpl_data():
    client = FPLDataClient()
    raw = client.get_general_data()

    if isinstance(raw, dict):
        players = pd.DataFrame(raw.get("elements", []))
        teams = pd.DataFrame(raw.get("teams", []))
        general = raw
    elif isinstance(raw, (list, tuple)):
        if len(raw) >= 2:
            players = pd.DataFrame(raw[0])
            teams = pd.DataFrame(raw[1])
        elif len(raw) == 1:
            players = pd.DataFrame(raw[0])
            teams = pd.DataFrame()
        else:
            players = pd.DataFrame()
            teams = pd.DataFrame()
        general = {"elements": players.to_dict('records'), "teams": teams.to_dict('records')}
    else:
        players = pd.DataFrame()
        teams = pd.DataFrame()
        general = {}

    fixtures = client.fetch_fpl_fixtures()
    all_players_df = process_and_merge_data(players, teams, fixtures)
    return client, general, all_players_df

def create_preferences_sidebar():
    st.sidebar.header("🎯 Suggestion Preferences")
    preferences = {}

    with st.sidebar.expander("Weighting Factors", expanded=True):
        preferences['form_weight'] = st.slider("Form Importance", 0.0, 3.0, 1.5, 0.1, key="form_weight")
        st.caption(f"Form weight: {preferences['form_weight']:.2f}")

        preferences['points_weight'] = st.slider("Total Points Importance", 0.0, 3.0, 1.0, 0.1, key="points_weight")
        st.caption(f"Total points weight: {preferences['points_weight']:.2f}")

        preferences['ep_weight'] = st.slider("Expected Points Importance", 0.0, 3.0, 2.0, 0.1, key="ep_weight")
        st.caption(f"Expected points weight: {preferences['ep_weight']:.2f}")

        preferences['differential_weight'] = st.slider("Differential Preference", 0.0, 2.0, 0.5, 0.1, key="differential_weight")
        st.caption(f"Differential weight: {preferences['differential_weight']:.2f}")

    with st.sidebar.expander("Filters", expanded=False):
        preferences['min_form'] = st.slider("Minimum Form", 0.0, 10.0, 3.0, 0.5, key="min_form")
        st.caption(f"Don't suggest players with form below {preferences['min_form']:.1f}")

        preferences['max_ownership'] = st.slider("Maximum Ownership %", 1.0, 100.0, 50.0, 1.0, key="max_ownership")
        st.caption(f"Avoid players owned by more than {preferences['max_ownership']:.0f}%")

        preferences['budget'] = st.slider("Transfer Budget (£m)", 0.0, 5.0, 2.0, 0.1, key="budget")
        st.caption(f"Budget for transfers: £{preferences['budget']:.1f}m")

    return preferences

def show_chat_messages():
    if "messages" not in st.session_state:
        st.session_state.messages = []

    for message in st.session_state.messages:
        with st.chat_message(message["role"]):
            st.markdown(message["content"])

def show_enhanced_main_app():
    fpl_client, fpl_general, all_players_df = load_fpl_data()

    if "fpl_id" not in st.session_state:
        st.session_state.fpl_id = None

    manager_info = {}
    try:
        manager_info = fpl_client.get_user_team_info(st.session_state.get("fpl_id"))
    except Exception as e:
        st.write("DEBUG: error fetching manager info:", e)

    manager_name = "Manager"
    try:
        manager_name = manager_info.get('entry', {}).get('name', 'Manager')
    except Exception:
        manager_name = "Manager"

    st.sidebar.title(f"{manager_name} 👋")
    prefs = create_preferences_sidebar()
    st.session_state['preferences'] = prefs

    # Initialize agent if not present
    if 'enhanced_agent' not in st.session_state or st.session_state.enhanced_agent is None:
        st.session_state.enhanced_agent = EnhancedFPLAgent(fpl_general, all_players_df, fpl_client)

    # Get team data
    team_data = {}
    try:
        team_data = fpl_client.get_manager_team(st.session_state.get("fpl_id"))
    except Exception as e:
        st.write("DEBUG: error fetching team_data:", e)
        team_data = None

    tab1, tab2 = st.tabs(["📊 My Team", "AI Assistant"])

    with tab1:
        st.header("Your Team Overview")
        if team_data:
            user_squad_ids = [p['element'] for p in team_data.get('picks', [])]
            try:
                user_squad_df = all_players_df.loc[user_squad_ids]
            except Exception:
                user_squad_df = all_players_df[all_players_df.index.isin(user_squad_ids)]

            create_team_summary_metrics(user_squad_df)

            display_option = st.selectbox("Choose display format:", ["Player Cards", "Formatted Table"])
            if display_option == "Player Cards":
                captain_id = next((p['element'] for p in team_data.get('picks', []) if p.get('is_captain')), None)
                vice_captain_id = next((p['element'] for p in team_data.get('picks', []) if p.get('is_vice_captain')), None)
                display_team_with_photos(user_squad_df, team_data.get('picks', []), captain_id, vice_captain_id)
            else:
                display_formatted_table(user_squad_df)
        else:
            st.error("Could not fetch your FPL team. Please check your FPL ID.")

    with tab2:
        st.header("🤖 AI Assistant")
        show_chat_messages()

    # Place chat input **outside** the tabs
    prompt = st.chat_input("Ask a question or request transfer / captain advice...", key="chat_input_one")

    if prompt:
        if 'messages' not in st.session_state:
            st.session_state.messages = []

        st.session_state.messages.append({"role":"user","content":prompt})
        with st.chat_message("user"):
            st.markdown(prompt)

        if st.session_state.enhanced_agent is None:
            st.error("Agent not initialized.")
            return

        if team_data is None:
            st.error("No team data available. Ensure your FPL ID is correct.")
            return

        with st.spinner("Thinking..."):
            try:
                response_text = st.session_state.enhanced_agent.generate_intelligent_response(
                    prompt, user_team_data=team_data, preferences=prefs)
            except Exception as e:
                st.error(f"Error during agent response: {e}")
                response_text = None

        if response_text:
            st.session_state.messages.append({"role":"assistant","content":response_text})
            with st.chat_message("assistant"):
                st.markdown(response_text)

def main():
    try:
        fpl_client, fpl_general, all_players_df = load_fpl_data()

        if "fpl_id" not in st.session_state or st.session_state.fpl_id is None:
            show_welcome_section(fpl_general)
            with st.form("fpl_id_form"):
                fpl_id = st.text_input("Enter your FPL ID:", placeholder="e.g., 123456", key="fpl_id_input")
                submitted = st.form_submit_button("Get Advice")
                if submitted and fpl_id:
                    try:
                        st.session_state.fpl_id = int(fpl_id)
                    except ValueError:
                        st.error("FPL ID must be a number.")
                        return
                    st.experimental_rerun()
        else:
            show_enhanced_main_app()
    except Exception as e:
        st.error(f"Application error: {str(e)}")
        if Config.DEBUG:
            st.exception(e)

if __name__ == "__main__":
    main()
