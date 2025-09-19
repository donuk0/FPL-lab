# app/ui/team_display.py
import streamlit as st
import pandas as pd
from typing import Dict, Any, List

def get_player_photo_url(player_code: int) -> str:
    return f"https://resources.premierleague.com/premierleague/photos/players/250x250/p{player_code}.png"

def create_team_summary_metrics(user_squad_df: pd.DataFrame):
    st.markdown("### Team Summary")
    c1, c2, c3, c4 = st.columns(4)
    total_value = user_squad_df['now_cost'].sum() / 10 if not user_squad_df.empty else 0
    total_points = user_squad_df['total_points'].sum() if not user_squad_df.empty else 0
    avg_form = user_squad_df['form'].mean() if not user_squad_df.empty else 0
    injury_concerns = len(user_squad_df[user_squad_df.get('status','a') != 'a']) if not user_squad_df.empty else 0

    c1.metric("Total Value", f"£{total_value:.1f}m")
    c2.metric("Total Points", f"{total_points}")
    c3.metric("Avg. Form", f"{avg_form:.2f}")
    c4.metric("Injury Concerns", f"{injury_concerns}")
    st.markdown("---")

def display_formatted_table(user_squad_df: pd.DataFrame):
    df = user_squad_df.copy()
    if 'code' in df.columns:
        df['Photo'] = df['code'].apply(get_player_photo_url)
    else:
        df['Photo'] = ""
    cols = ['Photo','web_name','team_name','element_type','now_cost','total_points','form']
    cols = [c for c in cols if c in df.columns]
    st.dataframe(df[cols], use_container_width=True, hide_index=True)

def _player_card_html(player, is_captain: bool, is_vc: bool):
    photo = get_player_photo_url(getattr(player, "code", ""))
    cap_badge = " 👑" if is_captain else " (VC)" if is_vc else ""
    name = getattr(player, "web_name", "Unknown")
    event_points = getattr(player, "event_points", 0)
    price = getattr(player, "now_cost", 0) / 10
    form = getattr(player, "form", 0)

    html = f"""
    <div style="border-radius:10px;padding:8px;text-align:center;border:1px solid #ddd;background:#fff;">
      <img src="{photo}" style="width:72px;height:72px;border-radius:50%;object-fit:cover"/>
      <div style="font-weight:600;margin-top:6px">{name}{cap_badge}</div>
      <div style="font-size:12px;color:#555;margin-top:4px">
        GW: <b>{event_points}</b> • £{price:.1f}m • Form {form}
      </div>
    </div>
    """
    return html

def display_team_with_photos(user_squad_df: pd.DataFrame, picks_data: List[Dict[str, Any]], captain_id: int, vice_captain_id: int):
    positions = {1:'Goalkeepers', 2:'Defenders', 3:'Midfielders', 4:'Forwards'}
    for pos_id, pos_name in positions.items():
        st.markdown(f"#### {pos_name}")
        pos_df = user_squad_df[user_squad_df.get('element_type') == pos_id]
        if pos_df.empty:
            st.info(f"No {pos_name} in your team.")
            continue

        players = list(pos_df.itertuples())
        # show rows of max 5 cards for responsiveness
        for i in range(0, len(players), 5):
            row = players[i:i+5]
            cols = st.columns(len(row))
            for col, player in zip(cols, row):
                is_captain = (player.Index == captain_id)
                is_vc = (player.Index == vice_captain_id)
                with col:
                    st.markdown(_player_card_html(player, is_captain, is_vc), unsafe_allow_html=True)
