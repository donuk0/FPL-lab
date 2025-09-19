import pandas as pd
import numpy as np
from typing import Dict, List, Tuple

def select_starting_xi(squad_df):
    """Select the best starting XI from a 15-player squad"""
    
    # Formation constraints
    formations = [
        {'gk': 1, 'def': 3, 'mid': 5, 'fwd': 2},  # 3-5-2
        {'gk': 1, 'def': 3, 'mid': 4, 'fwd': 3},  # 3-4-3
        {'gk': 1, 'def': 4, 'mid': 4, 'fwd': 2},  # 4-4-2
        {'gk': 1, 'def': 4, 'mid': 3, 'fwd': 3},  # 4-3-3
        {'gk': 1, 'def': 5, 'mid': 3, 'fwd': 2},  # 5-3-2
        {'gk': 1, 'def': 5, 'mid': 4, 'fwd': 1},  # 5-4-1
    ]
    
    best_xi = None
    best_score = 0
    best_formation = None
    
    for formation in formations:
        xi = select_formation_xi(squad_df, formation)
        if xi is not None:
            score = calculate_xi_score(xi)
            if score > best_score:
                best_score = score
                best_xi = xi
                best_formation = formation
    
    return {
        'starting_xi': best_xi,
        'formation': best_formation,
        'total_score': best_score
    }

def select_formation_xi(squad_df, formation):
    """Select XI for a specific formation"""
    
    selected_players = []
    
    # Position mapping
    position_map = {1: 'gk', 2: 'def', 3: 'mid', 4: 'fwd'}
    
    for pos_id, pos_name in position_map.items():
        pos_players = squad_df[
            (squad_df['element_type'] == pos_id) &
            (squad_df['status'] == 'a')  # Available players only
        ].copy()
        
        if len(pos_players) < formation[pos_name]:
            return None  # Cannot field this formation
        
        # Sort by expected points and form
        pos_players['selection_score'] = (
            pos_players['ep_next'] * 0.6 + 
            pos_players['form'] * 0.4
        )
        
        # Select top players for this position
        selected = pos_players.nlargest(formation[pos_name], 'selection_score')
        selected_players.extend(selected.index.tolist())
    
    return squad_df.loc[selected_players]

def calculate_xi_score(xi_df):
    """Calculate total score for a starting XI"""
    if xi_df is None or xi_df.empty:
        return 0
    
    # Weight expected points heavily, add form bonus
    total_score = (
        xi_df['ep_next'].sum() * 1.0 +
        xi_df['form'].sum() * 0.3 +
        xi_df['total_points'].sum() * 0.1
    )
    
    return total_score

def suggest_captain_and_vice(xi_df):
    """Suggest captain and vice-captain from starting XI"""
    
    if xi_df is None or xi_df.empty:
        return None, None
    
    # Calculate captaincy score
    xi_df = xi_df.copy()
    xi_df['captain_score'] = (
        xi_df['ep_next'] * 0.5 +
        xi_df['form'] * 0.3 +
        xi_df['total_points'] * 0.2
    )
    
    # Sort by captain score
    sorted_players = xi_df.sort_values('captain_score', ascending=False)
    
    captain = sorted_players.iloc[0] if len(sorted_players) > 0 else None
    vice_captain = sorted_players.iloc[1] if len(sorted_players) > 1 else None
    
    return captain, vice_captain

def analyze_bench_strength(squad_df):
    """Analyze the strength of bench players"""
    
    # Assuming first 11 are starting (simplified)
    bench_players = squad_df.tail(4)  # Last 4 players as bench
    
    bench_analysis = {
        'total_bench_points': bench_players['total_points'].sum(),
        'avg_bench_form': bench_players['form'].mean(),
        'bench_value': bench_players['now_cost'].sum() / 10,
        'playable_bench': len(bench_players[bench_players['ep_next'] > 2.0])
    }
    
    return bench_analysis

def get_formation_string(formation):
    """Convert formation dict to string representation"""
    return f"{formation['def']}-{formation['mid']}-{formation['fwd']}"