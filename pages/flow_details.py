import streamlit as st
import pandas as pd
from datetime import datetime
from utils.data_processor import filter_dataframe


def show_flow_details(df: pd.DataFrame):
    """Display detailed flow logs table with advanced filtering."""
    st.title("📋 Flow Details")
    st.markdown("Explore individual flow records with advanced filtering and search capabilities.")
    st.markdown("---")
    
    # Advanced filters
    with st.expander("🔍 Advanced Filters", expanded=True):
        # Row 1: Basic filters
        col1, col2, col3, col4 = st.columns(4)
        
        with col1:
            # Time range
            time_range = st.date_input(
                "Date Range",
                value=(df['datetime'].min().date(), df['datetime'].max().date()),
                min_value=df['datetime'].min().date(),
                max_value=df['datetime'].max().date(),
                key="details_date_range"
            )
        
        with col2:
            # Traffic accepted filter
            traffic_accepted = st.selectbox(
                "Traffic Status",
                ['All', 'Allowed', 'Denied'],
                key="details_traffic_accepted"
            )
        
        with col3:
            # Protocol filter
            protocols = ['All'] + list(df['protocol_name'].dropna().unique())
            selected_protocol = st.selectbox(
                "Protocol",
                protocols,
                key="details_protocol"
            )
        
        with col4:
            # Flow state filter
            flow_states = ['All'] + list(df['flow_state_name'].dropna().unique())
            selected_flow_state = st.selectbox(
                "Flow State",
                flow_states,
                key="details_flow_state"
            )
        
        # Row 2: IP and Port filters
        col1, col2, col3, col4 = st.columns(4)
        
        with col1:
            # Source IP filter
            src_ip_filter = st.text_input(
                "Source IP (contains)",
                placeholder="e.g., 100.74",
                key="src_ip_filter"
            )
        
        with col2:
            # Destination IP filter
            dest_ip_filter = st.text_input(
                "Destination IP (contains)",
                placeholder="e.g., 20.48",
                key="dest_ip_filter"
            )
        
        with col3:
            # Port filter
            port_filter = st.text_input(
                "Port (source or dest)",
                placeholder="e.g., 443",
                key="port_filter"
            )
        
        with col4:
            # Traffic direction
            directions = ['All', 'Inbound', 'Outbound']
            selected_direction = st.selectbox(
                "Direction",
                directions,
                key="details_direction"
            )
        
        # Row 3: Advanced options
        col1, col2, col3, col4 = st.columns(4)
        
        with col1:
            # Minimum bytes filter
            min_bytes = st.number_input(
                "Min Bytes",
                min_value=0,
                value=0,
                key="min_bytes_filter"
            )
        
        with col2:
            # Maximum results
            max_results = st.number_input(
                "Max Results",
                min_value=10,
                max_value=10000,
                value=1000,
                step=100,
                key="max_results"
            )
        
        with col3:
            # Sort by
            sort_columns = ['datetime', 'total_bytes', 'total_packets', 'src_ip', 'dest_ip']
            sort_by = st.selectbox(
                "Sort By",
                sort_columns,
                key="sort_by"
            )
        
        with col4:
            # Sort order
            sort_order = st.radio(
                "Sort Order",
                ['Descending', 'Ascending'],
                horizontal=True,
                key="sort_order"
            )
    
    # Apply filters
    filtered_df = df.copy()
    
    # Time range filter
    if len(time_range) == 2:
        start_date = pd.to_datetime(time_range[0])
        end_date = pd.to_datetime(time_range[1]).replace(hour=23, minute=59, second=59)
        filtered_df = filtered_df[
            (filtered_df['datetime'] >= start_date) & 
            (filtered_df['datetime'] <= end_date)
        ]
    
    # Traffic accepted filter
    if traffic_accepted == 'Allowed':
        filtered_df = filtered_df[filtered_df['traffic_accepted'] == 'A']
    elif traffic_accepted == 'Denied':
        filtered_df = filtered_df[filtered_df['traffic_accepted'] == 'D']
    
    # Protocol filter
    if selected_protocol != 'All':
        filtered_df = filtered_df[filtered_df['protocol_name'] == selected_protocol]
    
    # Flow state filter
    if selected_flow_state != 'All':
        filtered_df = filtered_df[filtered_df['flow_state_name'] == selected_flow_state]
    
    # Direction filter
    if selected_direction != 'All':
        filtered_df = filtered_df[filtered_df['traffic_flow_name'] == selected_direction]
    
    # IP filters
    if src_ip_filter:
        filtered_df = filtered_df[filtered_df['src_ip'].str.contains(src_ip_filter, na=False)]
    
    if dest_ip_filter:
        filtered_df = filtered_df[filtered_df['dest_ip'].str.contains(dest_ip_filter, na=False)]
    
    # Port filter
    if port_filter:
        try:
            port_num = int(port_filter)
            filtered_df = filtered_df[
                (filtered_df['src_port'] == port_num) | 
                (filtered_df['dest_port'] == port_num)
            ]
        except:
            st.warning("Invalid port number")
    
    # Minimum bytes filter
    if min_bytes > 0:
        filtered_df = filtered_df[filtered_df['total_bytes'] >= min_bytes]
    
    # Sort
    ascending = (sort_order == 'Ascending')
    filtered_df = filtered_df.sort_values(sort_by, ascending=ascending)
    
    # Limit results
    total_matches = len(filtered_df)
    filtered_df = filtered_df.head(max_results)
    
    # Display statistics
    st.markdown("---")
    
    col1, col2, col3, col4, col5 = st.columns(5)
    
    with col1:
        st.metric("Total Matches", f"{total_matches:,}")
    
    with col2:
        st.metric("Displayed", f"{len(filtered_df):,}")
    
    with col3:
        if len(filtered_df) > 0:
            allowed_pct = (filtered_df['traffic_accepted'] == 'A').sum() / len(filtered_df) * 100
            st.metric("Allowed %", f"{allowed_pct:.1f}%")
        else:
            st.metric("Allowed %", "N/A")
    
    with col4:
        if len(filtered_df) > 0:
            total_gb = filtered_df['total_bytes'].sum() / 1024 / 1024 / 1024
            st.metric("Total Traffic", f"{total_gb:.2f} GB")
        else:
            st.metric("Total Traffic", "0 GB")
    
    with col5:
        if len(filtered_df) > 0:
            unique_ips = len(set(filtered_df['src_ip'].unique()) | set(filtered_df['dest_ip'].unique()))
            st.metric("Unique IPs", f"{unique_ips:,}")
        else:
            st.metric("Unique IPs", "0")
    
    # Display the data table
    st.markdown("---")
    st.subheader("📊 Flow Records")
    
    if len(filtered_df) > 0:
        # Select columns to display
        display_columns = [
            'datetime', 'src_ip', 'dest_ip', 'src_port', 'dest_port',
            'protocol_name', 'traffic_flow_name', 'traffic_accepted_name',
            'flow_state_name', 'total_bytes', 'total_packets', 'rule'
        ]
        
        # Create display dataframe
        display_df = filtered_df[display_columns].copy()
        
        # Format datetime
        display_df['datetime'] = display_df['datetime'].dt.strftime('%Y-%m-%d %H:%M:%S')
        
        # Rename columns for display
        display_df.columns = [
            'Time', 'Source IP', 'Dest IP', 'Src Port', 'Dest Port',
            'Protocol', 'Direction', 'Status', 'Flow State', 
            'Bytes', 'Packets', 'Rule'
        ]
        
        # Display with custom formatting
        st.dataframe(
            display_df,
            use_container_width=True,
            height=600,
            column_config={
                "Bytes": st.column_config.NumberColumn(
                    "Bytes",
                    format="%d",
                ),
                "Packets": st.column_config.NumberColumn(
                    "Packets",
                    format="%d",
                ),
                "Src Port": st.column_config.NumberColumn(
                    "Src Port",
                    format="%d",
                ),
                "Dest Port": st.column_config.NumberColumn(
                    "Dest Port",
                    format="%d",
                ),
            }
        )
        
        # Quick statistics
        st.markdown("---")
        st.subheader("📈 Quick Statistics")
        
        col1, col2 = st.columns(2)
        
        with col1:
            # Top ports
            st.markdown("**Top Destination Ports**")
            top_ports = filtered_df['dest_port'].value_counts().head(5)
            port_df = pd.DataFrame({
                'Port': top_ports.index,
                'Count': top_ports.values
            })
            st.dataframe(port_df, use_container_width=True)
        
        with col2:
            # Protocol distribution
            st.markdown("**Protocol Distribution**")
            protocol_counts = filtered_df['protocol_name'].value_counts()
            proto_df = pd.DataFrame({
                'Protocol': protocol_counts.index,
                'Count': protocol_counts.values
            })
            st.dataframe(proto_df, use_container_width=True)
        
        # Export options
        st.markdown("---")
        st.subheader("📥 Export Options")
        
        col1, col2, col3 = st.columns(3)
        
        with col1:
            # Export filtered data
            csv_data = filtered_df.to_csv(index=False)
            st.download_button(
                label=f"Download All {len(filtered_df)} Records (CSV)",
                data=csv_data,
                file_name=f"flow_details_{datetime.now().strftime('%Y%m%d_%H%M%S')}.csv",
                mime="text/csv"
            )
        
        with col2:
            # Export summary
            summary_data = {
                'Filter Settings': [
                    f"Date Range: {time_range[0]} to {time_range[1]}" if len(time_range) == 2 else "All dates",
                    f"Traffic Status: {traffic_accepted}",
                    f"Protocol: {selected_protocol}",
                    f"Flow State: {selected_flow_state}",
                    f"Direction: {selected_direction}",
                    f"Source IP Filter: {src_ip_filter or 'None'}",
                    f"Dest IP Filter: {dest_ip_filter or 'None'}",
                    f"Port Filter: {port_filter or 'None'}",
                    f"Min Bytes: {min_bytes}"
                ],
                'Results': [
                    f"Total Matches: {total_matches}",
                    f"Displayed: {len(filtered_df)}",
                    f"Total Bytes: {filtered_df['total_bytes'].sum():,}",
                    f"Total Packets: {filtered_df['total_packets'].sum():,}",
                    f"Unique Source IPs: {filtered_df['src_ip'].nunique()}",
                    f"Unique Dest IPs: {filtered_df['dest_ip'].nunique()}",
                    f"Allowed Flows: {(filtered_df['traffic_accepted'] == 'A').sum()}",
                    f"Denied Flows: {(filtered_df['traffic_accepted'] == 'D').sum()}",
                    ""
                ]
            }
            
            summary_df = pd.DataFrame(summary_data)
            st.download_button(
                label="Download Filter Summary",
                data=summary_df.to_csv(index=False),
                file_name=f"flow_filter_summary_{datetime.now().strftime('%Y%m%d_%H%M%S')}.csv",
                mime="text/csv"
            )
        
        with col3:
            # Export unique IPs
            all_ips = sorted(set(filtered_df['src_ip'].unique()) | set(filtered_df['dest_ip'].unique()))
            ips_df = pd.DataFrame({'IP_Address': all_ips})
            
            st.download_button(
                label=f"Download {len(all_ips)} Unique IPs",
                data=ips_df.to_csv(index=False),
                file_name=f"unique_ips_{datetime.now().strftime('%Y%m%d_%H%M%S')}.csv",
                mime="text/csv"
            )
    
    else:
        st.warning("No flows match the current filter criteria. Try adjusting your filters.")
        
        # Show filter summary even when no results
        st.markdown("---")
        st.subheader("Current Filters")
        
        filter_summary = f"""
        - **Date Range:** {time_range[0]} to {time_range[1] if len(time_range) == 2 else time_range[0]}
        - **Traffic Status:** {traffic_accepted}
        - **Protocol:** {selected_protocol}
        - **Flow State:** {selected_flow_state}
        - **Direction:** {selected_direction}
        - **Source IP Filter:** {src_ip_filter or 'None'}
        - **Dest IP Filter:** {dest_ip_filter or 'None'}
        - **Port Filter:** {port_filter or 'None'}
        - **Min Bytes:** {min_bytes}
        """
        
        st.markdown(filter_summary)
