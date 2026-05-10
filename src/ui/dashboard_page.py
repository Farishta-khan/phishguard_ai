import streamlit as st

from src.agents.input_agent import InputProcessingAgent
from src.agents.phishing_agent import PhishingDetectionAgent
from src.agents.url_agent import URLAnalysisAgent
from src.agents.soc_agent import SOCAnalystAgent
from src.agents.awareness_agent import SecurityAwarenessAgent
from src.ui.components import render_risk_meter, render_threat_card
from src.ui.report_page import render_report_section

def perform_analysis(text):
    """Executes the full multi-agent pipeline."""
    input_agent = InputProcessingAgent()
    phishing_agent = PhishingDetectionAgent()
    url_agent = URLAnalysisAgent()
    soc_agent = SOCAnalystAgent()
    awareness_agent = SecurityAwarenessAgent()
    
    # 1. Input Processing
    processed = input_agent.analyze_input(text)
    
    # 2. AI Phishing Analysis
    phishing_result = phishing_agent.detect_phishing(processed)
    
    # 3. Rule-based URL Analysis
    url_result = url_agent.analyze_urls(processed["urls"])
    
    # 4. SOC Technical Report Generation
    soc_report = soc_agent.generate_report(phishing_result, url_result)
    
    # 5. Security Awareness Coaching
    awareness_tips = awareness_agent.generate_explanation(phishing_result)
    
    return {
        "processed": processed,
        "phishing": phishing_result,
        "url": url_result,
        "soc": soc_report,
        "awareness": awareness_tips
    }

def get_risk_color(level: str) -> str:
    level = level.lower()
    if level == "critical": return "red"
    if level == "high": return "orange"
    if level == "medium": return "yellow"
    return "green"

def render_dashboard_page():
    """Renders the analysis dashboard with results."""
    st.title("📊 Analysis Dashboard")
    
    if st.button("← New Analysis"):
        st.session_state.stage = "upload"
        st.session_state.analysis_result = None
        st.rerun()
        
    if st.session_state.analysis_result is None:
        with st.spinner("Analyzing content across multiple AI agents..."):
            try:
                result = perform_analysis(st.session_state.uploaded_text)
                st.session_state.analysis_result = result
            except Exception as e:
                st.error(f"An error occurred during analysis: {e}")
                return
    
    result = st.session_state.analysis_result
    phish = result["phishing"]
    url = result["url"]
    aware = result["awareness"]
    
    st.markdown("---")
    
    # Header Risk Indicator
    risk_level = phish.get("risk_level", "Unknown")
    color = get_risk_color(risk_level)
    
    st.markdown(f"### Overall Risk Level: :{color}[**{risk_level.upper()}**]")
    render_risk_meter(phish.get("phishing_probability", 0))
    
    st.markdown("---")
    
    # Side-by-side friendly vs technical split
    col1, col2 = st.columns(2)
    with col1:
        st.subheader("💡 Beginner-Friendly Breakdown")
        st.info(aware.get("friendly_explanation", "No explanation available."))
        st.success("🛡️ **Safety Tip:** " + aware.get("safety_tips", "Stay safe!"))
        
    with col2:
        st.subheader("🚨 Threat Indicators")
        if phish.get("detected_indicators"):
            for ind in phish["detected_indicators"]:
                st.markdown(f"- {ind}")
        else:
            st.markdown("✅ No explicit threat language found.")
            
        if url.get("detected_threats"):
            st.markdown("**URL Warnings:**")
            for ut in url["detected_threats"]:
                st.markdown(f"- 🔗 {ut}")

    st.markdown("---")
    
    # Expandable Technical Report Section
    render_report_section(result)
