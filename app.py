import streamlit as st

import src.ui.upload_page as upload_page
import src.ui.dashboard_page as dashboard_page

def main():
    st.set_page_config(
        page_title="PhishGuard AI", 
        page_icon="🛡️", 
        layout="wide"
    )

    # Initialize session state variables
    if "stage" not in st.session_state:
        st.session_state.stage = "upload"
    if "analysis_result" not in st.session_state:
        st.session_state.analysis_result = None
    if "uploaded_text" not in st.session_state:
        st.session_state.uploaded_text = ""
    if "error" not in st.session_state:
        st.session_state.error = None

    # Handle stage routing
    if st.session_state.stage == "upload":
        upload_page.render_upload_page()
    elif st.session_state.stage == "dashboard":
        dashboard_page.render_dashboard_page()

if __name__ == "__main__":
    main()
