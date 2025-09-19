import streamlit as st
import pandas as pd
import requests
from typing import Dict, Any, List, Optional

FPL_API_URLS = {
    "bootstrap": "https://fantasy.premierleague.com/api/bootstrap-static/",
    "fixtures": "https://fantasy.premierleague.com/api/fixtures/",
    "gameweek_history": "https://fantasy.premierleague.com/api/element-summary/{player_id}/",
    "user_team": "https://fantasy.premierleague.com/api/entry/{team_id}/event/{gameweek}/picks/",
    "user_info": "https://fantasy.premierleague.com/api/entry/{team_id}/",
}

class FPLDataClient:
    def __init__(self):
        self.base_url = "https://fantasy.premierleague.com/api/"

    @st.cache_data(ttl=3600)
    def get_general_data(_self) -> Dict[str, Any]:
        """Fetches and caches the main FPL data."""
        try:
            response = requests.get(f"{_self.base_url}bootstrap-static/")
            response.raise_for_status()
            data = response.json()
            return data
        except requests.exceptions.RequestException as e:
            st.error(f"Error fetching FPL data: {e}")
            return {}

    @st.cache_data(ttl=3600)
    def fetch_fpl_fixtures(_self):
        try:
            response = requests.get(FPL_API_URLS["fixtures"])
            response.raise_for_status()
            return pd.DataFrame(response.json())
        except requests.exceptions.RequestException:
            return pd.DataFrame()
            
    def get_current_gameweek(self):
        data = self.get_general_data()
        for event in data['events']:
            if event['is_current']:
                return event['id']
        return 1

    @st.cache_data
    def get_user_team_info(_self, manager_id: int) -> Optional[Dict[str, Any]]:
        try:
            url = FPL_API_URLS["user_info"].format(team_id=manager_id)
            response = requests.get(url)
            response.raise_for_status()
            return response.json()
        except requests.exceptions.RequestException as e:
            st.error(f"Error fetching manager info: {e}. Ensure the FPL ID is correct and public.")
            return None

    @st.cache_data
    def get_manager_team(_self, manager_id: int) -> Optional[Dict[str, Any]]:
        try:
            current_gameweek = _self.get_current_gameweek()
            url = FPL_API_URLS["user_team"].format(team_id=manager_id, gameweek=current_gameweek)
            response = requests.get(url)
            response.raise_for_status()
            return response.json()
        except requests.exceptions.RequestException as e:
            st.error(f"Error fetching manager data: {e}. Ensure the FPL ID is correct and public.")
            return None
    
    @st.cache_data(ttl=3600)
    def get_gameweek_points_for_player(_self, player_id: int, gameweek: int) -> int:
        """Fetches a player's points for a specific gameweek."""
        try:
            url = FPL_API_URLS["gameweek_history"].format(player_id=player_id)
            response = requests.get(url)
            response.raise_for_status()
            data = response.json()
            
            history_df = pd.DataFrame(data.get('history', []))
            
            if not history_df.empty and gameweek in history_df['round'].values:
                return history_df[history_df['round'] == gameweek]['total_points'].iloc[0]
            
            return 0
        except requests.exceptions.RequestException as e:
            st.error(f"Error fetching player history: {e}")
            return 0

def get_player_name_map(data: Dict[str, Any]) -> Dict[int, str]:
    player_map = {p['id']: p['web_name'] for p in data.get('elements', [])}
    return player_map

def get_team_map(data: Dict[str, Any]) -> Dict[int, str]:
    team_map = {t['id']: t['name'] for t in data.get('teams', [])}
    return team_map