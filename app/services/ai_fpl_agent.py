# app/services/ai_fpl_agent.py
import os
import json
from typing import Dict, Any, List, Optional
import pandas as pd
from config import Config

# try to import google generative ai if available
try:
    import google.generativeai as genai
except Exception:
    genai = None

class EnhancedFPLAgent:
    """Enhanced FPL AI Agent with Gemini integration (defensive and compatible)."""

    def __init__(self, fpl_data, all_players_df: pd.DataFrame, fpl_data_client):
        self.fpl_data = fpl_data
        self.all_players_df = all_players_df.copy()
        self.fpl_data_client = fpl_data_client
        self.conversation_history: List[Dict[str,str]] = []
        self.model = None

        # configure model if API key present and library available
        if getattr(Config, "GEMINI_API_KEY", None) and genai is not None:
            try:
                genai.configure(api_key=Config.GEMINI_API_KEY)
                self.model = genai.GenerativeModel('gemini-1.5-flash')
            except Exception:
                self.model = None

        self.fpl_context = self._build_fpl_context()

    def _build_fpl_context(self) -> str:
        return (
            "You are an expert Fantasy Premier League (FPL) assistant with deep strategic knowledge.\n"
            "Be concise, give reasoning, and prefer actionable suggestions.\n"
        )

    def analyze_query_intent(self, query: str) -> Dict[str, Any]:
        query_lower = query.lower()
        intents = {
            'team_analysis': ['analyze my team', 'how is my team', 'team performance', 'team review'],
            'transfer_advice': ['transfer', 'sell', 'buy', 'replace', 'upgrade', 'downgrade'],
            'captain_advice': ['captain', 'armband', 'who to captain', 'captaincy'],
        }
        mentioned_players = self.extract_player_names(query)
        primary_intent = None
        confidence = 0
        for intent, keywords in intents.items():
            matches = sum(1 for kw in keywords if kw in query_lower)
            if matches > confidence:
                confidence = matches
                primary_intent = intent
        return {'intent': primary_intent or 'general_question', 'confidence': confidence, 'mentioned_players': mentioned_players, 'query': query}

    def extract_player_names(self, query: str) -> List[str]:
        found = []
        q = query.lower()
        for _, row in self.all_players_df.iterrows():
            try:
                if pd.notna(row.get('web_name')) and row['web_name'].lower() in q:
                    found.append(row['web_name'])
                elif pd.notna(row.get('second_name')) and row['second_name'].lower() in q:
                    found.append(row['web_name'])
            except Exception:
                continue
        return list(set(found))

    # Accept both explicit 'user_team_data' param and also older 'team_data' via kwargs
    def generate_intelligent_response(self, query: str, user_team_data: Optional[dict] = None, preferences: Optional[dict] = None, **kwargs) -> str:
        # support callers that pass team_data keyword (legacy)
        if user_team_data is None and 'team_data' in kwargs:
            user_team_data = kwargs.get('team_data')

        self.conversation_history.append({"role": "user", "content": query})
        if not self.model:
            # fall back to a local heuristic summary if model not configured
            summary = self._analyze_user_team(user_team_data) if user_team_data else "No team data available"
            # basic deterministic reply using heuristics and preferences
            reply = f"(Local agent) {summary}\n\nQ: {query}\nA: I recommend considering your top form players as captain; specify players if you want a direct comparison."
            self.conversation_history.append({"role": "assistant", "content": reply})
            return reply

        # build prompt for model
        prefs = preferences or {}
        team_text = self._analyze_user_team(user_team_data) if user_team_data else "No team data available"
        prompt = f"{self.fpl_context}\nTEAM DATA:\n{team_text}\nPREFERENCES: {json.dumps(prefs)}\nQUESTION: {query}\n\nProvide a concise, prioritized recommendation with reasons."

        try:
            response = self.model.generate_content(prompt)
            text = getattr(response, "text", str(response))
            self.conversation_history.append({"role": "assistant", "content": text})
            return text
        except Exception as e:
            return f"Model error: {str(e)}"

    def _analyze_user_team(self, user_team_data: dict) -> str:
        if not user_team_data:
            return "No team data available"
        squad_ids = [p['element'] for p in user_team_data.get('picks', [])]
        # defensive selection
        try:
            squad = self.all_players_df.loc[squad_ids].copy()
        except Exception:
            squad = self.all_players_df[self.all_players_df.index.isin(squad_ids)].copy()

        total_value = round(squad['now_cost'].sum() / 10, 1) if not squad.empty else 0
        total_points = int(squad['total_points'].sum()) if not squad.empty else 0
        avg_form = round(squad['form'].mean(), 2) if not squad.empty else 0
        return f"Team value £{total_value}m, total points {total_points}, avg form {avg_form}."
