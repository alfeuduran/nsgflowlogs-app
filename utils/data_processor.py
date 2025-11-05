import pandas as pd
from datetime import datetime
from typing import Dict, List, Tuple, Optional
import streamlit as st


@st.cache_data
def load_flow_logs(file_path: str = 'data.csv') -> pd.DataFrame:
    """Load and parse NSG flow logs from CSV file."""
    df = pd.read_csv(file_path)
    
    # Convert Unix timestamp to datetime
    df['datetime'] = pd.to_datetime(df['timestamp'], unit='s')
    
    # Parse flow state
    df['flow_state_name'] = df['flow_state'].map({
        'B': 'Begin',
        'C': 'Continue', 
        'E': 'End'
    })
    
    # Parse traffic accepted
    df['traffic_accepted_name'] = df['traffic_accepted'].map({
        'A': 'Allowed',
        'D': 'Denied'
    })
    
    # Parse traffic flow direction
    df['traffic_flow_name'] = df['traffic_flow'].map({
        'I': 'Inbound',
        'O': 'Outbound'
    })
    
    # Parse protocol
    df['protocol_name'] = df['protocol'].map({
        'T': 'TCP',
        'U': 'UDP'
    })
    
    # Clean numeric columns - replace 'null' with 0
    numeric_cols = ['packets', 'bytes', 'more_packets', 'more_bytes']
    for col in numeric_cols:
        df[col] = pd.to_numeric(df[col], errors='coerce').fillna(0).astype(int)
    
    # Calculate total packets and bytes
    df['total_packets'] = df['packets'] + df['more_packets']
    df['total_bytes'] = df['bytes'] + df['more_bytes']
    
    # Extract hour for time-based analysis
    df['hour'] = df['datetime'].dt.hour
    
    # Determine if IP is internal (100.x.x.x range in this case)
    df['src_is_internal'] = df['src_ip'].str.startswith('100.')
    df['dest_is_internal'] = df['dest_ip'].str.startswith('100.')
    
    return df


def get_traffic_over_time(df: pd.DataFrame, time_unit: str = 'minute') -> pd.DataFrame:
    """Aggregate traffic volume over time."""
    if time_unit == 'minute':
        df['time_bucket'] = df['datetime'].dt.floor('T')
    elif time_unit == 'hour':
        df['time_bucket'] = df['datetime'].dt.floor('H')
    else:  # second
        df['time_bucket'] = df['datetime'].dt.floor('S')
    
    agg_df = df.groupby(['time_bucket', 'traffic_accepted_name']).agg({
        'total_bytes': 'sum',
        'total_packets': 'sum',
        'src_ip': 'count'  # count of flows
    }).reset_index()
    
    agg_df.rename(columns={'src_ip': 'flow_count'}, inplace=True)
    return agg_df


def get_top_talkers(df: pd.DataFrame, n: int = 10) -> Tuple[pd.DataFrame, pd.DataFrame]:
    """Get top source and destination IPs by traffic volume."""
    # Top sources
    top_sources = df.groupby('src_ip').agg({
        'total_bytes': 'sum',
        'total_packets': 'sum',
        'dest_ip': 'nunique'  # unique destinations
    }).reset_index()
    top_sources.rename(columns={'dest_ip': 'unique_destinations'}, inplace=True)
    top_sources = top_sources.sort_values('total_bytes', ascending=False).head(n)
    
    # Top destinations
    top_destinations = df.groupby('dest_ip').agg({
        'total_bytes': 'sum',
        'total_packets': 'sum',
        'src_ip': 'nunique'  # unique sources
    }).reset_index()
    top_destinations.rename(columns={'src_ip': 'unique_sources'}, inplace=True)
    top_destinations = top_destinations.sort_values('total_bytes', ascending=False).head(n)
    
    return top_sources, top_destinations


def get_port_distribution(df: pd.DataFrame, port_type: str = 'dest') -> pd.DataFrame:
    """Get distribution of traffic by port."""
    port_col = f'{port_type}_port'
    
    port_dist = df.groupby(port_col).agg({
        'total_bytes': 'sum',
        'total_packets': 'sum',
        'src_ip': 'count'  # flow count
    }).reset_index()
    
    port_dist.rename(columns={'src_ip': 'flow_count'}, inplace=True)
    port_dist = port_dist.sort_values('total_bytes', ascending=False)
    
    # Add service names for common ports
    service_map = {
        22: 'SSH', 23: 'Telnet', 25: 'SMTP', 53: 'DNS', 
        80: 'HTTP', 443: 'HTTPS', 445: 'SMB', 3389: 'RDP',
        3306: 'MySQL', 5432: 'PostgreSQL', 6379: 'Redis',
        8080: 'HTTP-Alt', 8443: 'HTTPS-Alt', 8444: 'Unknown-8444',
        9093: 'Kafka', 6666: 'IRC'
    }
    
    port_dist['service'] = port_dist[port_col].map(service_map).fillna('Other')
    
    return port_dist


def get_protocol_distribution(df: pd.DataFrame) -> pd.DataFrame:
    """Get distribution of traffic by protocol."""
    proto_dist = df.groupby('protocol_name').agg({
        'total_bytes': 'sum',
        'total_packets': 'sum',
        'src_ip': 'count'
    }).reset_index()
    
    proto_dist.rename(columns={'src_ip': 'flow_count'}, inplace=True)
    return proto_dist


def get_flow_state_distribution(df: pd.DataFrame) -> pd.DataFrame:
    """Get distribution of flow states."""
    state_dist = df.groupby(['flow_state_name', 'traffic_accepted_name']).agg({
        'total_bytes': 'sum',
        'total_packets': 'sum',
        'src_ip': 'count'
    }).reset_index()
    
    state_dist.rename(columns={'src_ip': 'flow_count'}, inplace=True)
    return state_dist


def get_security_metrics(df: pd.DataFrame) -> Dict:
    """Calculate security-related metrics."""
    total_flows = len(df)
    allowed_flows = len(df[df['traffic_accepted'] == 'A'])
    denied_flows = len(df[df['traffic_accepted'] == 'D'])
    
    metrics = {
        'total_flows': total_flows,
        'allowed_flows': allowed_flows,
        'denied_flows': denied_flows,
        'acceptance_rate': (allowed_flows / total_flows * 100) if total_flows > 0 else 0,
        'denial_rate': (denied_flows / total_flows * 100) if total_flows > 0 else 0,
        'total_bytes': df['total_bytes'].sum(),
        'total_packets': df['total_packets'].sum(),
        'unique_sources': df['src_ip'].nunique(),
        'unique_destinations': df['dest_ip'].nunique(),
        'unique_ports': df['dest_port'].nunique(),
    }
    
    return metrics


def get_network_connections(df: pd.DataFrame, min_bytes: int = 1000) -> pd.DataFrame:
    """Get network connections for topology visualization."""
    # Aggregate connections between IPs
    connections = df.groupby(['src_ip', 'dest_ip']).agg({
        'total_bytes': 'sum',
        'total_packets': 'sum',
        'traffic_accepted': lambda x: (x == 'A').sum(),  # count allowed
        'src_port': 'nunique',  # unique source ports
        'dest_port': 'nunique'  # unique dest ports
    }).reset_index()
    
    connections.rename(columns={
        'traffic_accepted': 'allowed_flows',
        'src_port': 'unique_src_ports',
        'dest_port': 'unique_dest_ports'
    }, inplace=True)
    
    # Filter by minimum bytes to reduce noise
    connections = connections[connections['total_bytes'] >= min_bytes]
    
    # Add internal/external classification
    connections['src_is_internal'] = connections['src_ip'].str.startswith('100.')
    connections['dest_is_internal'] = connections['dest_ip'].str.startswith('100.')
    connections['connection_type'] = connections.apply(
        lambda x: 'Internal' if x['src_is_internal'] and x['dest_is_internal'] 
        else 'External', axis=1
    )
    
    return connections


def detect_suspicious_patterns(df: pd.DataFrame) -> Dict[str, pd.DataFrame]:
    """Detect potentially suspicious patterns in the traffic."""
    suspicious = {}
    
    # High denial rate by source IP
    src_denial = df.groupby('src_ip').agg({
        'traffic_accepted': [lambda x: (x == 'D').sum(), 'count']
    }).reset_index()
    src_denial.columns = ['src_ip', 'denied_flows', 'total_flows']
    src_denial['denial_rate'] = src_denial['denied_flows'] / src_denial['total_flows'] * 100
    suspicious['high_denial_sources'] = src_denial[src_denial['denial_rate'] > 50].sort_values('denied_flows', ascending=False)
    
    # Unusual ports (not in common list)
    common_ports = [22, 23, 25, 53, 80, 443, 445, 3306, 3389, 5432, 6379, 8080, 8443, 8444, 9093, 6666]
    unusual_ports = df[~df['dest_port'].isin(common_ports)].groupby('dest_port').agg({
        'total_bytes': 'sum',
        'src_ip': 'nunique',
        'dest_ip': 'nunique'
    }).reset_index()
    unusual_ports.columns = ['port', 'total_bytes', 'unique_sources', 'unique_destinations']
    suspicious['unusual_ports'] = unusual_ports.sort_values('total_bytes', ascending=False).head(20)
    
    # Port scanning behavior (many ports from single source)
    port_scan = df.groupby('src_ip').agg({
        'dest_port': 'nunique',
        'dest_ip': 'nunique',
        'traffic_accepted': lambda x: (x == 'D').sum()
    }).reset_index()
    port_scan.columns = ['src_ip', 'unique_ports', 'unique_destinations', 'denied_attempts']
    suspicious['potential_port_scans'] = port_scan[port_scan['unique_ports'] > 10].sort_values('unique_ports', ascending=False)
    
    return suspicious


def filter_dataframe(df: pd.DataFrame, 
                    time_range: Optional[Tuple[datetime, datetime]] = None,
                    src_ips: Optional[List[str]] = None,
                    dest_ips: Optional[List[str]] = None,
                    ports: Optional[List[int]] = None,
                    protocols: Optional[List[str]] = None,
                    flow_states: Optional[List[str]] = None,
                    traffic_accepted: Optional[str] = None) -> pd.DataFrame:
    """Apply filters to the dataframe."""
    filtered_df = df.copy()
    
    if time_range:
        filtered_df = filtered_df[
            (filtered_df['datetime'] >= time_range[0]) & 
            (filtered_df['datetime'] <= time_range[1])
        ]
    
    if src_ips:
        filtered_df = filtered_df[filtered_df['src_ip'].isin(src_ips)]
    
    if dest_ips:
        filtered_df = filtered_df[filtered_df['dest_ip'].isin(dest_ips)]
    
    if ports:
        filtered_df = filtered_df[
            filtered_df['src_port'].isin(ports) | 
            filtered_df['dest_port'].isin(ports)
        ]
    
    if protocols:
        filtered_df = filtered_df[filtered_df['protocol'].isin(protocols)]
    
    if flow_states:
        filtered_df = filtered_df[filtered_df['flow_state'].isin(flow_states)]
    
    if traffic_accepted:
        filtered_df = filtered_df[filtered_df['traffic_accepted'] == traffic_accepted]
    
    return filtered_df
