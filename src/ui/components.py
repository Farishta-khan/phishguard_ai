import streamlit as st

def render_risk_meter(probability: int):
    """Renders a visual progress bar indicating the phishing probability."""
    st.write(f"**Phishing Risk Probability:** {probability}%")
    
    color = "#10b981" # Green
    if probability > 70:
        color = "#ef4444" # Red
    elif probability > 30:
        color = "#f59e0b" # Orange
        
    st.markdown(
        f"""
        <div style="width: 100%; background-color: #2b2b2b; border-radius: 5px; margin-bottom: 20px;">
            <div style="width: {probability}%; background-color: {color}; height: 20px; border-radius: 5px; transition: width 0.5s ease-in-out;"></div>
        </div>
        """,
        unsafe_allow_html=True
    )

def render_threat_card(title: str, content: str):
    """Renders a stylized threat card."""
    st.markdown(
        f"""
        <div style="padding: 15px; border-radius: 10px; border: 1px solid #444; background-color: #1e1e1e; margin-bottom: 10px;">
            <h4 style="margin-top: 0; color: #f87171;">{title}</h4>
            <p style="margin-bottom: 0;">{content}</p>
        </div>
        """,
        unsafe_allow_html=True
    )
