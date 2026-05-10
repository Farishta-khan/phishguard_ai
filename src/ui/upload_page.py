import streamlit as st

def render_upload_page():
    """Renders the main input page for submitting content."""
    # Centered title and description
    st.markdown("<h1 style='text-align: center;'>🛡️ PhishGuard AI</h1>", unsafe_allow_html=True)
    st.markdown("<h3 style='text-align: center; color: #9ca3af;'>Detect Phishing, Scams, and Malicious URLs</h3>", unsafe_allow_html=True)
    
    st.write("")
    st.write("")
    
    # Input container
    st.write("Submit an email, text message, or suspicious URL below to run a comprehensive AI security analysis.")
    
    input_text = st.text_area(
        "Suspicious Content Input:", 
        height=150, 
        placeholder="Paste email content, SMS text, or URL here..."
    )
    
    st.write("")
    
    # Centered button
    col1, col2, col3 = st.columns([1, 2, 1])
    with col2:
        if st.button("Analyze Content", use_container_width=True, type="primary"):
            if not input_text.strip():
                st.warning("Please enter some content to analyze before proceeding.")
            else:
                st.session_state.uploaded_text = input_text
                st.session_state.stage = "dashboard"
                st.rerun()
