import streamlit as st
import pandas as pd
from utils.data_processor import load_flow_logs, get_security_metrics
import os

# Page configuration
st.set_page_config(
    page_title="NSG Flow Logs Analyzer",
    page_icon="🔒",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Apply custom theme
from config.theme import apply_theme
st.markdown(apply_theme(), unsafe_allow_html=True)

# Initialize session state
if 'data' not in st.session_state:
    st.session_state.data = None
    st.session_state.metrics = None

# Sidebar navigation
st.sidebar.title("🔒 NSG Flow Logs Analyzer")
st.sidebar.markdown("---")

# Page selection
page = st.sidebar.radio(
    "Navigation",
    ["🏠 Overview", "📊 Traffic Analysis", "🛡️ Security Dashboard", 
     "🌐 Network Topology", "📋 Flow Details"]
)

# Load data
@st.cache_data
def load_data():
    """Load and cache the flow logs data."""
    try:
        df = load_flow_logs('data.csv')
        metrics = get_security_metrics(df)
        return df, metrics
    except Exception as e:
        st.error(f"Error loading data: {str(e)}")
        return None, None

# Load data on first run
if st.session_state.data is None:
    with st.spinner("Loading flow logs data..."):
        st.session_state.data, st.session_state.metrics = load_data()

# Main content area
if st.session_state.data is not None:
    # Overview page
    if page == "🏠 Overview":
        st.title("NSG Flow Logs Overview")
        st.markdown("---")
        
        # Display key metrics
        col1, col2, col3, col4 = st.columns(4)
        
        with col1:
            st.metric(
                label="Total Flows",
                value=f"{st.session_state.metrics['total_flows']:,}"
            )
        
        with col2:
            st.metric(
                label="Acceptance Rate",
                value=f"{st.session_state.metrics['acceptance_rate']:.1f}%",
                delta="Target: 95%"
            )
        
        with col3:
            st.metric(
                label="Total Data Volume",
                value=f"{st.session_state.metrics['total_bytes']/1024/1024/1024:.2f} GB"
            )
        
        with col4:
            st.metric(
                label="Unique Sources",
                value=f"{st.session_state.metrics['unique_sources']:,}"
            )
        
        st.markdown("---")
        
        # Additional metrics
        col1, col2, col3, col4 = st.columns(4)
        
        with col1:
            st.metric(
                label="Allowed Flows",
                value=f"{st.session_state.metrics['allowed_flows']:,}",
                delta=f"{st.session_state.metrics['acceptance_rate']:.1f}%"
            )
        
        with col2:
            st.metric(
                label="Denied Flows",
                value=f"{st.session_state.metrics['denied_flows']:,}",
                delta=f"-{st.session_state.metrics['denial_rate']:.1f}%"
            )
        
        with col3:
            st.metric(
                label="Unique Destinations",
                value=f"{st.session_state.metrics['unique_destinations']:,}"
            )
        
        with col4:
            st.metric(
                label="Unique Ports",
                value=f"{st.session_state.metrics['unique_ports']:,}"
            )
        
        # Time range info
        st.markdown("---")
        st.subheader("📅 Data Time Range")
        
        time_info = st.session_state.data[['datetime']].agg(['min', 'max'])
        col1, col2 = st.columns(2)
        
        with col1:
            st.info(f"**Start Time:** {time_info.loc['min', 'datetime']}")
        
        with col2:
            st.info(f"**End Time:** {time_info.loc['max', 'datetime']}")
        
        # Quick insights
        st.markdown("---")
        st.subheader("🔍 Quick Insights")
        
        col1, col2 = st.columns(2)
        
        with col1:
            st.markdown("**Top Protocol:**")
            top_protocol = st.session_state.data.groupby('protocol_name')['total_bytes'].sum().idxmax()
            st.info(f"{top_protocol}")
        
        with col2:
            st.markdown("**Most Active Hour:**")
            most_active = st.session_state.data.groupby('hour')['total_bytes'].sum().idxmax()
            st.info(f"{most_active}:00 - {most_active+1}:00")
    
    # Import and run page modules
    elif page == "📊 Traffic Analysis":
        from pages.traffic_analysis import show_traffic_analysis
        show_traffic_analysis(st.session_state.data)
    
    elif page == "🛡️ Security Dashboard":
        from pages.security_dashboard import show_security_dashboard
        show_security_dashboard(st.session_state.data, st.session_state.metrics)
    
    elif page == "🌐 Network Topology":
        from pages.network_topology import show_network_topology
        show_network_topology(st.session_state.data)
    
    elif page == "📋 Flow Details":
        from pages.flow_details import show_flow_details
        show_flow_details(st.session_state.data)

else:
    st.error("Failed to load data. Please check if 'data.csv' exists in the application directory.")

# Footer
st.sidebar.markdown("---")
st.sidebar.markdown("**NSG Flow Logs Analyzer v1.0**")
st.sidebar.markdown("Built with Streamlit & Plotly")
