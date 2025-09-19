import pandas as pd
import numpy as np
from typing import List, Dict, Any

def optimize_squad_pulp(all_players_df, current_squad_ids, must_have_ids, budget, available_players, num_transfers):
    """Optimize squad using basic heuristics (simplified version)"""
    
    # Filter available players based on budget and form
    available_df = all_players_df[
        (all_players_df['now_cost'] <= budget * 10) &
        (all_players_df['form'] >= 3.0) &
        (~all_players_df['is_unavailable']) &
        (~all_players_df.index.isin(current_squad_ids))  # Not already in squad
    ]
    
    if available_df.empty:
        return []
    
    # Sort by advanced value and return top suggestions
    top_suggestions = available_df.nlargest(num_transfers * 3, 'advanced_value')
    
    return top_suggestions.index.tolist()[:num_transfers]

def generate_player_justification(player_data, all_players_df):
    """Generate justification for player selection"""
    reasons = []
    
    if player_data['form'] > 6.0:
        reasons.append(f"Excellent recent form ({player_data['form']})")
    
    if player_data['ep_next'] > 6.0:
        reasons.append(f"High expected points next GW ({player_data['ep_next']})")
    
    if player_data['selected_by_percent'] < 10.0:
        reasons.append(f"Great differential pick ({player_data['selected_by_percent']:.1f}% owned)")
    
    if player_data['total_points'] > 100:
        reasons.append(f"Strong season performance ({player_data['total_points']} points)")
    
    return " • ".join(reasons) if reasons else "Solid all-around pick"

def analyze_transfer_impact(player_out, player_in, all_players_df):
    """Analyze the impact of a specific transfer"""
    
    if player_out.name not in all_players_df.index or player_in.name not in all_players_df.index:
        return "Player data not found"
    
    out_data = all_players_df.loc[player_out.name]
    in_data = all_players_df.loc[player_in.name]
    
    price_diff = (in_data['now_cost'] - out_data['now_cost']) / 10
    form_diff = in_data['form'] - out_data['form']
    points_diff = in_data['total_points'] - out_data['total_points']
    
    analysis = {
        'price_change': price_diff,
        'form_improvement': form_diff,
        'points_difference': points_diff,
        'recommendation': 'Hold' if price_diff > 2.0 and form_diff < 1.0 else 'Consider'
    }
    
    return analysis

def find_transfer_targets(all_players_df, position, max_price, min_form=3.0):
    """Find transfer targets for a specific position and budget"""
    
    position_map = {'GK': 1, 'DEF': 2, 'MID': 3, 'FWD': 4}
    pos_id = position_map.get(position.upper(), 3)
    
    targets = all_players_df[
        (all_players_df['element_type'] == pos_id) &
        (all_players_df['now_cost'] <= max_price * 10) &
        (all_players_df['form'] >= min_form) &
        (all_players_df['status'] == 'a')  # Available
    ]
    
    # Sort by advanced value
    return targets.nlargest(5, 'advanced_value')