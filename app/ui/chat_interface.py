import streamlit as st

def show_enhanced_chat_page(enhanced_agent, fpl_data_client, preferences):
    """Enhanced chat interface with context awareness"""
    st.title("🤖 Talk to FPLBot")
    
    # Quick action buttons
    st.subheader("Quick Questions")
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        if st.button("📊 Analyze My Team"):
            st.session_state.quick_query = "analyze my team performance"
    
    with col2:
        if st.button("🔄 Transfer Tips"):
            st.session_state.quick_query = "suggest transfers based on my preferences"
    
    with col3:
        if st.button("👑 Captain Pick"):
            st.session_state.quick_query = "who should I captain this gameweek"
    
    with col4:
        if st.button("💎 Differentials"):
            st.session_state.quick_query = "suggest some differential picks"
    
    # Initialize chat history
    if "messages" not in st.session_state:
        st.session_state.messages = [
            {"role": "assistant", "content": "Hi! I'm your enhanced FPL assistant. I can analyze your team, suggest transfers based on your preferences, compare players, and much more. What would you like to know?"}
        ]
    
    # Display chat messages
    for message in st.session_state.messages:
        with st.chat_message(message["role"]):
            st.markdown(message["content"])

    # Handle quick queries
    if hasattr(st.session_state, 'quick_query'):
        query = st.session_state.quick_query
        delattr(st.session_state, 'quick_query')
    else:
        query = st.chat_input("Ask me anything about your FPL team...")

    if query:
        # Add user message
        st.session_state.messages.append({"role": "user", "content": query})
        with st.chat_message("user"):
            st.markdown(query)
        
        # Generate enhanced response
        with st.chat_message("assistant"):
            with st.spinner("Analyzing your team and preferences..."):
                team_data = fpl_data_client.get_manager_team(st.session_state.fpl_id)
                if not team_data:
                    response = "I couldn't fetch your team data. Please check your FPL ID and try again."
                else:
                    response = enhanced_agent.generate_intelligent_response(
                        query=query, 
                        user_team_data=team_data, 
                        preferences=preferences
                    )
                st.markdown(response)
        
        st.session_state.messages.append({"role": "assistant", "content": response})
        st.rerun()