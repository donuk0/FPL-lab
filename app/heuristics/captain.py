import pandas as pd
from typing import Dict, Any

def get_captain_suggestion(all_players_df, team_data):
    """Get captain suggestion based on team data"""
    
    if not team_data:
        return {"player_name": "No data", "reasoning_metrics": {}}
    
    user_squad_ids = [p['element'] for p in team_data.get('picks', [])]
    user_squad_df = all_players_df.loc[user_squad_ids]
    
    # Find the best captain option
    captain_candidates = user_squad_df[
        (user_squad_df['status'] == 'a') &  # Available
        (user_squad_df['ep_next'] > 4.0)    # Decent expected points
    ]
    
    if captain_candidates.empty:
        best_captain = user_squad_df.iloc[0]
    else:
        # Weight by expected points and form
        captain_candidates['captain_score'] = (
            captain_candidates['ep_next'] * 0.6 +
            captain_candidates['form'] * 0.4
        )
        best_captain = captain_candidates.loc[captain_candidates['captain_score'].idxmax()]
    
    return {
        "player_name": best_captain['web_name'],
        "reasoning_metrics": {
            "expected_points": best_captain['ep_next'],
            "form": best_captain['form'],
            "ownership": best_captain['selected_by_percent']
        }
    }