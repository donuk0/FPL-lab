# app/core/data_processor.py
import pandas as pd
import numpy as np

def process_and_merge_data(fpl_players: pd.DataFrame, fpl_teams: pd.DataFrame, fixtures_df: pd.DataFrame) -> pd.DataFrame:
    # Defensive: ensure inputs are DataFrames
    fpl_players = pd.DataFrame(fpl_players) if fpl_players is not None else pd.DataFrame()
    fpl_teams = pd.DataFrame(fpl_teams) if fpl_teams is not None else pd.DataFrame()
    fixtures_df = pd.DataFrame(fixtures_df) if fixtures_df is not None else pd.DataFrame()

    # Ensure canonical id column exists: many FPL exports use 'id' or 'id' in elements
    if 'id' in fpl_players.columns and 'fpl_player_id' not in fpl_players.columns:
        fpl_players = fpl_players.rename(columns={'id':'fpl_player_id'})

    # If index is actually player id, keep it but also ensure column exists
    if fpl_players.index.name in (None, '') and 'fpl_player_id' not in fpl_players.columns and fpl_players.index.notna().any():
        # only set if values look integer-ish
        try:
            fpl_players = fpl_players.reset_index().rename(columns={'index':'fpl_player_id'})
        except Exception:
            pass

    if 'fpl_player_id' not in fpl_players.columns:
        fpl_players['fpl_player_id'] = range(1, len(fpl_players)+1)

    # Minimal conversions used by UI
    for col in ['now_cost','total_points','form','code','element_type','minutes','status','web_name','team']:
        if col in fpl_players.columns:
            # attempt numeric for numeric columns
            if col in ['now_cost','total_points','form','minutes','code','element_type']:
                fpl_players[col] = pd.to_numeric(fpl_players[col], errors='coerce').fillna(0)
            else:
                fpl_players[col] = fpl_players[col].fillna('')

    # set index to fpl_player_id for easy loc by id (many callers expect this)
    fpl_players.set_index('fpl_player_id', inplace=True, drop=False)

    # add team_name if teams frame present
    team_map = {}
    if not fpl_teams.empty and 'id' in fpl_teams.columns and 'name' in fpl_teams.columns:
        team_map = pd.Series(fpl_teams['name'].values, index=fpl_teams['id']).to_dict()
        fpl_players['team_name'] = fpl_players['team'].map(team_map) if 'team' in fpl_players.columns else ''

    # ensure essential columns exist so UI doesn't crash
    for required in ['now_cost','total_points','form','code','web_name','event_points','status','element_type','team_name']:
        if required not in fpl_players.columns:
            fpl_players[required] = 0 if required in ['now_cost','total_points','form','event_points'] else ''

    return fpl_players
