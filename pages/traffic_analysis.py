import streamlit as st
import pandas as pd
from utils.data_processor import (
    get_traffic_over_time, get_top_talkers, get_port_distribution, 
    get_protocol_distribution, filter_dataframe
)
from utils.chart_builder import (
    create_traffic_timeline, create_top_talkers_chart, 
    create_port_distribution_chart, create_protocol_chart
)


def show_traffic_analysis(df: pd.DataFrame):
    """Display traffic analysis page."""
    st.title("📊 Traffic Analysis")
    st.markdown("Analyze network traffic patterns, volumes, and trends over time.")
    st.markdown("---")
    
    # Filters section
    with st.expander("🔍 Filters", expanded=True):
        col1, col2, col3, col4 = st.columns(4)
        
        with col1:
            # Time range filter
            time_range = st.date_input(
                "Date Range",
                value=(df['datetime'].min().date(), df['datetime'].max().date()),
                min_value=df['datetime'].min().date(),
                max_value=df['datetime'].max().date(),
                key="traffic_date_range"
            )
        
        with col2:
            # Protocol filter
            protocols = ['All'] + list(df['protocol_name'].unique())
            selected_protocol = st.selectbox("Protocol", protocols, key="traffic_protocol")
        
        with col3:
            # Traffic type filter
            traffic_types = ['All', 'Allowed', 'Denied']
            selected_traffic = st.selectbox("Traffic Type", traffic_types, key="traffic_type")
        
        with col4:
            # Flow direction filter
            directions = ['All', 'Inbound', 'Outbound']
            selected_direction = st.selectbox("Direction", directions, key="traffic_direction")
    
    # Apply filters
    filtered_df = df.copy()
    
    if len(time_range) == 2:
        start_date = pd.to_datetime(time_range[0])
        end_date = pd.to_datetime(time_range[1]).replace(hour=23, minute=59, second=59)
        filtered_df = filtered_df[
            (filtered_df['datetime'] >= start_date) & 
            (filtered_df['datetime'] <= end_date)
        ]
    
    if selected_protocol != 'All':
        filtered_df = filtered_df[filtered_df['protocol_name'] == selected_protocol]
    
    if selected_traffic != 'All':
        filtered_df = filtered_df[filtered_df['traffic_accepted_name'] == selected_traffic]
    
    if selected_direction != 'All':
        filtered_df = filtered_df[filtered_df['traffic_flow_name'] == selected_direction]
    
    # Display filtered data stats
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        st.metric("Filtered Flows", f"{len(filtered_df):,}")
    
    with col2:
        total_gb = filtered_df['total_bytes'].sum() / 1024 / 1024 / 1024
        st.metric("Total Traffic", f"{total_gb:.2f} GB")
    
    with col3:
        avg_flow_size = filtered_df['total_bytes'].mean() / 1024
        st.metric("Avg Flow Size", f"{avg_flow_size:.2f} KB")
    
    with col4:
        unique_connections = len(filtered_df.groupby(['src_ip', 'dest_ip']))
        st.metric("Unique Connections", f"{unique_connections:,}")
    
    st.markdown("---")
    
    # Time series analysis
    st.subheader("📈 Traffic Over Time")
    
    col1, col2, col3 = st.columns([1, 1, 2])
    
    with col1:
        time_unit = st.selectbox("Time Granularity", ['minute', 'hour'], key="time_unit")
    
    with col2:
        metric_type = st.selectbox("Metric", ['bytes', 'packets', 'flows'], key="metric_type")
    
    # Get time series data
    if metric_type == 'flows':
        traffic_timeline = get_traffic_over_time(filtered_df, time_unit)
        timeline_chart = create_traffic_timeline(traffic_timeline, 'flows')
    else:
        traffic_timeline = get_traffic_over_time(filtered_df, time_unit)
        timeline_chart = create_traffic_timeline(traffic_timeline, metric_type)
    
    st.plotly_chart(timeline_chart, use_container_width=True)
    
    # Top talkers
    st.markdown("---")
    st.subheader("🏆 Top Talkers")
    
    col1, col2 = st.columns([1, 3])
    
    with col1:
        top_n = st.slider("Number of Top IPs", 5, 20, 10, key="top_n")
    
    top_sources, top_destinations = get_top_talkers(filtered_df, top_n)
    talkers_chart = create_top_talkers_chart(top_sources, top_destinations)
    st.plotly_chart(talkers_chart, use_container_width=True)
    
    # Port and protocol analysis
    st.markdown("---")
    
    col1, col2 = st.columns(2)
    
    with col1:
        st.subheader("🔌 Port Distribution")
        port_type = st.radio("Port Type", ['dest', 'src'], horizontal=True, key="port_type")
        port_dist = get_port_distribution(filtered_df, port_type)
        port_chart = create_port_distribution_chart(port_dist, top_n=10)
        st.plotly_chart(port_chart, use_container_width=True)
    
    with col2:
        st.subheader("📡 Protocol Distribution")
        proto_dist = get_protocol_distribution(filtered_df)
        proto_chart = create_protocol_chart(proto_dist)
        st.plotly_chart(proto_chart, use_container_width=True)
    
    # Traffic patterns
    st.markdown("---")
    st.subheader("🔄 Traffic Patterns")
    
    col1, col2 = st.columns(2)
    
    with col1:
        # Hourly pattern
        hourly_traffic = filtered_df.groupby('hour')['total_bytes'].sum().reset_index()
        hourly_traffic['total_gb'] = hourly_traffic['total_bytes'] / 1024 / 1024 / 1024
        
        st.markdown("**Hourly Traffic Pattern**")
        st.bar_chart(data=hourly_traffic.set_index('hour')['total_gb'], height=300)
    
    with col2:
        # Internal vs External traffic
        internal_traffic = filtered_df[
            filtered_df['src_is_internal'] & filtered_df['dest_is_internal']
        ]['total_bytes'].sum()
        
        external_traffic = filtered_df[
            ~(filtered_df['src_is_internal'] & filtered_df['dest_is_internal'])
        ]['total_bytes'].sum()
        
        traffic_split = pd.DataFrame({
            'Type': ['Internal', 'External'],
            'Bytes': [internal_traffic, external_traffic]
        })
        
        st.markdown("**Internal vs External Traffic**")
        st.bar_chart(data=traffic_split.set_index('Type')['Bytes'], height=300)
    
    # Export section
    st.markdown("---")
    
    with st.expander("📥 Export Data"):
        st.markdown("**Export Filtered Data**")
        
        col1, col2 = st.columns(2)
        
        with col1:
            # CSV export
            csv = filtered_df.to_csv(index=False)
            st.download_button(
                label="Download as CSV",
                data=csv,
                file_name="nsg_flow_logs_traffic_analysis.csv",
                mime="text/csv"
            )
        
        with col2:
            # Summary statistics
            summary = pd.DataFrame({
                'Metric': ['Total Flows', 'Total Bytes', 'Total Packets', 
                          'Unique Sources', 'Unique Destinations', 'Unique Ports'],
                'Value': [
                    len(filtered_df),
                    filtered_df['total_bytes'].sum(),
                    filtered_df['total_packets'].sum(),
                    filtered_df['src_ip'].nunique(),
                    filtered_df['dest_ip'].nunique(),
                    filtered_df['dest_port'].nunique()
                ]
            })
            
            st.download_button(
                label="Download Summary",
                data=summary.to_csv(index=False),
                file_name="traffic_analysis_summary.csv",
                mime="text/csv"
            )
