import streamlit as st

def render_report_section(result):
    """Renders the SOC Technical Report inside an expandable container."""
    soc = result["soc"]
    
    st.subheader("📋 Detailed Incident Report")
    
    with st.expander("View Full Technical Details", expanded=False):
        st.markdown(f"**Incident Summary:**\n\n{soc.get('incident_summary')}")
        st.markdown(f"**Technical Details:**\n\n{soc.get('technical_details')}")
        st.markdown(f"**Mitigation Steps:**\n\n{soc.get('mitigation_steps')}")
        
        st.markdown("---")
        st.markdown("### Raw Preprocessing Data")
        st.json(result["processed"])
