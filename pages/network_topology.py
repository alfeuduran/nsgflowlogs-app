import streamlit as st
import pandas as pd
import networkx as nx
from utils.data_processor import get_network_connections, filter_dataframe
from utils.chart_builder import create_network_topology, AZURE_COLORS
import plotly.graph_objects as go


def show_network_topology(df: pd.DataFrame):
    """Display network topology visualization page."""
    st.title("🌐 Network Topology")
    st.markdown("Visualize network connections and traffic flows between IP addresses.")
    st.markdown("---")
    
    # Filters and settings
    with st.expander("🔍 Topology Settings", expanded=True):
        col1, col2, col3, col4 = st.columns(4)
        
        with col1:
            # Minimum traffic threshold
            min_traffic_mb = st.slider(
                "Min Traffic (MB)",
                0.0, 100.0, 1.0,
                help="Filter connections with traffic below this threshold",
                key="min_traffic"
            )
            min_bytes = min_traffic_mb * 1024 * 1024
        
        with col2:
            # Layout type
            layout_type = st.selectbox(
                "Layout Algorithm",
                ['spring', 'circular', 'kamada_kawai'],
                help="Choose network layout algorithm",
                key="layout_type"
            )
        
        with col3:
            # Connection type filter
            connection_types = ['All', 'Internal Only', 'External Only']
            selected_conn_type = st.selectbox(
                "Connection Type",
                connection_types,
                key="conn_type"
            )
        
        with col4:
            # Traffic type
            traffic_filter = st.selectbox(
                "Traffic Type",
                ['All', 'Allowed Only', 'Denied Only'],
                key="traffic_type_topology"
            )
    
    # Time range filter
    col1, col2 = st.columns(2)
    
    with col1:
        time_range = st.date_input(
            "Date Range",
            value=(df['datetime'].min().date(), df['datetime'].max().date()),
            min_value=df['datetime'].min().date(),
            max_value=df['datetime'].max().date(),
            key="topology_date_range"
        )
    
    with col2:
        # Top connections limit
        top_connections = st.number_input(
            "Max Connections to Display",
            min_value=10,
            max_value=500,
            value=100,
            step=10,
            help="Limit the number of connections shown",
            key="max_connections"
        )
    
    # Apply filters
    filtered_df = df.copy()
    
    if len(time_range) == 2:
        start_date = pd.to_datetime(time_range[0])
        end_date = pd.to_datetime(time_range[1]).replace(hour=23, minute=59, second=59)
        filtered_df = filtered_df[
            (filtered_df['datetime'] >= start_date) & 
            (filtered_df['datetime'] <= end_date)
        ]
    
    if traffic_filter == 'Allowed Only':
        filtered_df = filtered_df[filtered_df['traffic_accepted'] == 'A']
    elif traffic_filter == 'Denied Only':
        filtered_df = filtered_df[filtered_df['traffic_accepted'] == 'D']
    
    # Get network connections
    connections = get_network_connections(filtered_df, min_bytes=int(min_bytes))
    
    # Filter by connection type
    if selected_conn_type == 'Internal Only':
        connections = connections[connections['connection_type'] == 'Internal']
    elif selected_conn_type == 'External Only':
        connections = connections[connections['connection_type'] == 'External']
    
    # Limit to top connections
    connections = connections.sort_values('total_bytes', ascending=False).head(top_connections)
    
    # Display connection statistics
    st.markdown("---")
    
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        st.metric("Total Connections", f"{len(connections):,}")
    
    with col2:
        unique_nodes = len(set(connections['src_ip'].unique()) | set(connections['dest_ip'].unique()))
        st.metric("Unique IPs", f"{unique_nodes:,}")
    
    with col3:
        total_traffic_gb = connections['total_bytes'].sum() / 1024 / 1024 / 1024
        st.metric("Total Traffic", f"{total_traffic_gb:.2f} GB")
    
    with col4:
        internal_conns = len(connections[connections['connection_type'] == 'Internal'])
        internal_pct = (internal_conns / len(connections) * 100) if len(connections) > 0 else 0
        st.metric("Internal Traffic", f"{internal_pct:.1f}%")
    
    # Network topology visualization
    st.markdown("---")
    st.subheader("📊 Network Graph")
    
    if len(connections) > 0:
        # Create the network topology
        topology_fig = create_network_topology(connections, layout_type)
        st.plotly_chart(topology_fig, use_container_width=True)
        
        # Connection details
        st.markdown("---")
        st.subheader("🔗 Top Connections")
        
        # Prepare connection details
        conn_details = connections[['src_ip', 'dest_ip', 'total_bytes', 'total_packets', 
                                   'allowed_flows', 'connection_type']].copy()
        conn_details['total_mb'] = conn_details['total_bytes'] / 1024 / 1024
        conn_details = conn_details.drop('total_bytes', axis=1)
        
        # Display as interactive table
        st.dataframe(
            conn_details.round(2),
            use_container_width=True,
            height=400
        )
        
        # Network analysis
        st.markdown("---")
        st.subheader("📈 Network Analysis")
        
        col1, col2 = st.columns(2)
        
        with col1:
            # Most connected nodes
            st.markdown("**Most Connected IPs**")
            
            # Calculate node degrees
            node_connections = {}
            for _, row in connections.iterrows():
                node_connections[row['src_ip']] = node_connections.get(row['src_ip'], 0) + 1
                node_connections[row['dest_ip']] = node_connections.get(row['dest_ip'], 0) + 1
            
            top_nodes = pd.DataFrame(
                [(ip, count) for ip, count in node_connections.items()],
                columns=['IP', 'Connections']
            ).sort_values('Connections', ascending=False).head(10)
            
            # Create bar chart
            fig = go.Figure(go.Bar(
                x=top_nodes['Connections'],
                y=top_nodes['IP'],
                orientation='h',
                marker_color=AZURE_COLORS['primary']
            ))
            
            fig.update_layout(
                title="Most Connected IPs",
                xaxis_title="Number of Connections",
                yaxis_title="IP Address",
                height=400,
                paper_bgcolor=AZURE_COLORS['background'],
                plot_bgcolor=AZURE_COLORS['background'],
                font={'color': AZURE_COLORS['text']}
            )
            
            st.plotly_chart(fig, use_container_width=True)
        
        with col2:
            # Traffic distribution by connection type
            st.markdown("**Traffic by Connection Type**")
            
            traffic_by_type = connections.groupby('connection_type').agg({
                'total_bytes': 'sum',
                'src_ip': 'count'
            }).reset_index()
            traffic_by_type.columns = ['Type', 'Total Bytes', 'Connection Count']
            traffic_by_type['Total GB'] = traffic_by_type['Total Bytes'] / 1024 / 1024 / 1024
            
            # Create pie chart
            fig = go.Figure(go.Pie(
                labels=traffic_by_type['Type'],
                values=traffic_by_type['Total Bytes'],
                hole=0.4,
                marker=dict(colors=[AZURE_COLORS['primary'], AZURE_COLORS['secondary']])
            ))
            
            fig.update_layout(
                title="Traffic Distribution",
                height=400,
                paper_bgcolor=AZURE_COLORS['background'],
                font={'color': AZURE_COLORS['text']}
            )
            
            st.plotly_chart(fig, use_container_width=True)
        
        # Network communities detection
        st.markdown("---")
        st.subheader("🔍 Network Communities")
        
        # Create network graph for community detection
        G = nx.Graph()
        for _, row in connections.iterrows():
            G.add_edge(row['src_ip'], row['dest_ip'], weight=row['total_bytes'])
        
        # Detect communities
        try:
            communities = list(nx.community.greedy_modularity_communities(G))
            
            st.markdown(f"**Detected {len(communities)} network communities**")
            
            # Display community information
            community_data = []
            for i, community in enumerate(communities):
                community_ips = list(community)
                internal_ips = [ip for ip in community_ips if ip.startswith('100.')]
                external_ips = [ip for ip in community_ips if not ip.startswith('100.')]
                
                community_data.append({
                    'Community': f"Community {i+1}",
                    'Total IPs': len(community_ips),
                    'Internal IPs': len(internal_ips),
                    'External IPs': len(external_ips),
                    'Sample IPs': ', '.join(community_ips[:3]) + ('...' if len(community_ips) > 3 else '')
                })
            
            community_df = pd.DataFrame(community_data)
            st.dataframe(community_df, use_container_width=True)
            
        except:
            st.info("Community detection requires more connected nodes.")
        
    else:
        st.warning("No connections found with the current filter settings. Try adjusting the filters.")
    
    # Export options
    st.markdown("---")
    
    with st.expander("📥 Export Network Data"):
        col1, col2 = st.columns(2)
        
        with col1:
            # Export connections
            if len(connections) > 0:
                csv_data = connections.to_csv(index=False)
                st.download_button(
                    label="Download Connections CSV",
                    data=csv_data,
                    file_name="network_connections.csv",
                    mime="text/csv"
                )
        
        with col2:
            # Export node list
            if len(connections) > 0:
                all_ips = set(connections['src_ip'].unique()) | set(connections['dest_ip'].unique())
                node_data = []
                
                for ip in all_ips:
                    is_internal = ip.startswith('100.')
                    out_traffic = connections[connections['src_ip'] == ip]['total_bytes'].sum()
                    in_traffic = connections[connections['dest_ip'] == ip]['total_bytes'].sum()
                    
                    node_data.append({
                        'IP': ip,
                        'Type': 'Internal' if is_internal else 'External',
                        'Outbound Traffic (MB)': out_traffic / 1024 / 1024,
                        'Inbound Traffic (MB)': in_traffic / 1024 / 1024,
                        'Total Traffic (MB)': (out_traffic + in_traffic) / 1024 / 1024
                    })
                
                nodes_df = pd.DataFrame(node_data).sort_values('Total Traffic (MB)', ascending=False)
                
                st.download_button(
                    label="Download Node List CSV",
                    data=nodes_df.to_csv(index=False),
                    file_name="network_nodes.csv",
                    mime="text/csv"
                )
