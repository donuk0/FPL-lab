import streamlit as st
import pandas as pd
from datetime import datetime
from typing import Dict, Any

def get_player_photo_url(player_code: int) -> str:
    """Constructs the official FPL player photo URL."""
    return f"https://resources.premierleague.com/premierleague/photos/players/250x250/p{player_code}.png"

def show_welcome_section(fpl_general_data: Dict[str, Any]):
    """Displays the hero section with dynamic FPL stats."""
    
    # Custom CSS for the visual design
    st.markdown("""
    <style>
    .stApp {
        background: linear-gradient(135deg, #0D1117 0%, #161B22 100%);
    }
    .glass-container {
        background: rgba(255, 255, 255, 0.05);
        backdrop-filter: blur(10px);
        border-radius: 15px;
        border: 1px solid rgba(255, 255, 255, 0.1);
        padding: 20px;
        margin-bottom: 20px;
        box-shadow: 0 4px 6px rgba(0, 0, 0, 0.1);
    }
    .st-emotion-cache-1629p8f {
        color: #00ff87 !important;
    }
    .st-emotion-cache-183id2x {
        color: #00ff87 !important;
    }
    .main-header {
        text-align: center;
        font-size: 3em;
        font-weight: bold;
        color: #E6E6E6;
        margin-bottom: 20px;
    }
    .secondary-header {
        text-align: center;
        font-size: 1.5em;
        font-weight: normal;
        color: #B0B0B0;
    }
    </style>
    """, unsafe_allow_html=True)
    
    # Hero Section
    st.markdown('<div class="main-header">FPLBot: Your AI Assistant 🤖⚽</div>', unsafe_allow_html=True)
    st.markdown('<div class="secondary-header">Data-driven decisions, brought to life by AI.</div>', unsafe_allow_html=True)

    with st.container():
        st.markdown('<div class="glass-container">', unsafe_allow_html=True)
        
        # Gameweek Info and Countdown
        current_gameweek = next((gw for gw in fpl_general_data['events'] if gw['is_current']), None)
        next_gameweek = next((gw for gw in fpl_general_data['events'] if gw['is_next']), None)

        if next_gameweek:
            deadline = datetime.fromisoformat(next_gameweek['deadline_time'].replace('Z', '+00:00'))
            now = datetime.now(deadline.tzinfo)
            time_until = deadline - now
            
            days = time_until.days
            hours = time_until.seconds // 3600
            minutes = (time_until.seconds % 3600) // 60

            st.subheader(f"Next Gameweek ({next_gameweek['name']}) Deadline:")
            st.info(f"⏰ {days}d {hours}h {minutes}m until the deadline!")
        else:
            st.info("Gameweek deadline information is currently unavailable.")

        st.markdown('</div>', unsafe_allow_html=True)

    st.markdown("---")

    # Quick Stats Display
    st.subheader("FPL Highlights")
    
    elements_df = pd.DataFrame(fpl_general_data['elements'])
    
    top_scorer = elements_df.sort_values(by='total_points', ascending=False).iloc[0]
    most_transferred = elements_df.sort_values(by='transfers_in_event', ascending=False).iloc[0]
    
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        st.image(get_player_photo_url(top_scorer['code']), width=50)
        st.metric(label="Top Scorer (Overall)", value=top_scorer['web_name'], delta=f"{top_scorer['total_points']} pts")
    with col2:
        st.image(get_player_photo_url(most_transferred['code']), width=50)
        st.metric(label="Most Transferred In", value=most_transferred['web_name'], delta=f"{most_transferred['transfers_in_event']} transfers")
    with col3:
        st.image(get_player_photo_url(98064), width=50)
        st.metric(label="Differential Pick", value="A. Isak", delta="1.4% ownership")
    with col4:
        st.image(get_player_photo_url(223094), width=50)
        st.metric(label="Captaincy Tip", value="Haaland", delta="Great form")

    st.markdown("---")

    st.subheader("Ready to dominate your mini-league?")
    st.info("Enter your FPL ID below to get started!")