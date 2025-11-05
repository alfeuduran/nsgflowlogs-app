import plotly.graph_objects as go
import plotly.express as px
from plotly.subplots import make_subplots
import pandas as pd
import networkx as nx
from typing import Dict, List, Optional, Tuple


# Azure-inspired color palette
AZURE_COLORS = {
    'primary': '#0078D4',      # Azure Blue
    'secondary': '#40E0D0',    # Turquoise
    'success': '#107C10',      # Green
    'warning': '#FFB900',      # Amber
    'danger': '#D13438',       # Red
    'info': '#5C2D91',         # Purple
    'light': '#F3F2F1',        # Light Gray
    'dark': '#323130',         # Dark Gray
    'background': '#1E1E1E',   # Dark Background
    'text': '#FFFFFF'          # White text
}

# Chart theme configuration
CHART_THEME = {
    'layout': {
        'paper_bgcolor': AZURE_COLORS['background'],
        'plot_bgcolor': AZURE_COLORS['background'],
        'font': {'color': AZURE_COLORS['text'], 'family': 'Segoe UI, Arial, sans-serif'},
        'hovermode': 'x unified',
        'margin': {'l': 50, 'r': 50, 't': 50, 'b': 50}
    },
    'xaxis': {
        'gridcolor': '#3A3A3A',
        'linecolor': '#3A3A3A',
        'tickfont': {'color': AZURE_COLORS['text']}
    },
    'yaxis': {
        'gridcolor': '#3A3A3A',
        'linecolor': '#3A3A3A',
        'tickfont': {'color': AZURE_COLORS['text']}
    }
}


def create_traffic_timeline(df: pd.DataFrame, metric: str = 'bytes') -> go.Figure:
    """Create a time series chart showing traffic over time."""
    fig = go.Figure()
    
    # Separate allowed and denied traffic
    for status, color in [('Allowed', AZURE_COLORS['success']), ('Denied', AZURE_COLORS['danger'])]:
        data = df[df['traffic_accepted_name'] == status]
        if len(data) > 0:
            y_values = data[f'total_{metric}'] if metric == 'bytes' else data['flow_count']
            
            fig.add_trace(go.Scatter(
                x=data['time_bucket'],
                y=y_values,
                name=status,
                mode='lines',
                line=dict(color=color, width=2),
                stackgroup='one' if metric == 'flows' else None,
                fill='tonexty' if metric == 'flows' else None
            ))
    
    title = f"Network Traffic Over Time ({metric.title()})"
    y_label = 'Bytes' if metric == 'bytes' else 'Packets' if metric == 'packets' else 'Flow Count'
    
    fig.update_layout(
        title=title,
        xaxis_title="Time",
        yaxis_title=y_label,
        **CHART_THEME['layout']
    )
    
    fig.update_xaxes(**CHART_THEME['xaxis'])
    fig.update_yaxes(**CHART_THEME['yaxis'])
    
    return fig


def create_top_talkers_chart(top_sources: pd.DataFrame, top_destinations: pd.DataFrame) -> go.Figure:
    """Create horizontal bar charts for top talkers."""
    fig = make_subplots(
        rows=1, cols=2,
        subplot_titles=('Top Source IPs', 'Top Destination IPs'),
        horizontal_spacing=0.1
    )
    
    # Top sources
    fig.add_trace(
        go.Bar(
            y=top_sources['src_ip'],
            x=top_sources['total_bytes'],
            orientation='h',
            name='Source IPs',
            marker_color=AZURE_COLORS['primary'],
            text=top_sources['total_bytes'].apply(lambda x: f'{x/1024/1024:.2f} MB'),
            textposition='auto'
        ),
        row=1, col=1
    )
    
    # Top destinations
    fig.add_trace(
        go.Bar(
            y=top_destinations['dest_ip'],
            x=top_destinations['total_bytes'],
            orientation='h',
            name='Destination IPs',
            marker_color=AZURE_COLORS['secondary'],
            text=top_destinations['total_bytes'].apply(lambda x: f'{x/1024/1024:.2f} MB'),
            textposition='auto'
        ),
        row=1, col=2
    )
    
    fig.update_layout(
        title="Top Network Talkers by Data Volume",
        showlegend=False,
        height=400,
        **CHART_THEME['layout']
    )
    
    fig.update_xaxes(title_text="Total Bytes", **CHART_THEME['xaxis'])
    fig.update_yaxes(**CHART_THEME['yaxis'])
    
    return fig


def create_port_distribution_chart(port_dist: pd.DataFrame, top_n: int = 10) -> go.Figure:
    """Create a donut chart for port distribution."""
    # Get top N ports and group others
    top_ports = port_dist.head(top_n).copy()
    other_bytes = port_dist.iloc[top_n:]['total_bytes'].sum()
    
    if other_bytes > 0:
        other_row = pd.DataFrame({
            'service': ['Others'],
            'total_bytes': [other_bytes],
            'dest_port': [0]
        })
        top_ports = pd.concat([top_ports, other_row], ignore_index=True)
    
    # Create labels with port numbers
    labels = top_ports.apply(
        lambda x: f"{x['service']} ({x['dest_port']})" if x['dest_port'] > 0 else 'Others',
        axis=1
    )
    
    fig = go.Figure(data=[go.Pie(
        labels=labels,
        values=top_ports['total_bytes'],
        hole=0.4,
        marker=dict(
            colors=px.colors.sequential.Blues_r[:len(top_ports)]
        ),
        textinfo='label+percent',
        textposition='auto'
    )])
    
    fig.update_layout(
        title="Traffic Distribution by Port",
        **CHART_THEME['layout']
    )
    
    return fig


def create_protocol_chart(proto_dist: pd.DataFrame) -> go.Figure:
    """Create a bar chart for protocol distribution."""
    fig = go.Figure()
    
    fig.add_trace(go.Bar(
        x=proto_dist['protocol_name'],
        y=proto_dist['total_bytes'],
        name='Bytes',
        marker_color=AZURE_COLORS['primary'],
        text=proto_dist['total_bytes'].apply(lambda x: f'{x/1024/1024:.2f} MB'),
        textposition='auto'
    ))
    
    fig.update_layout(
        title="Traffic Distribution by Protocol",
        xaxis_title="Protocol",
        yaxis_title="Total Bytes",
        **CHART_THEME['layout']
    )
    
    fig.update_xaxes(**CHART_THEME['xaxis'])
    fig.update_yaxes(**CHART_THEME['yaxis'])
    
    return fig


def create_flow_state_chart(state_dist: pd.DataFrame) -> go.Figure:
    """Create a stacked bar chart for flow states."""
    fig = go.Figure()
    
    states = state_dist['flow_state_name'].unique()
    statuses = state_dist['traffic_accepted_name'].unique()
    
    for status in statuses:
        data = state_dist[state_dist['traffic_accepted_name'] == status]
        color = AZURE_COLORS['success'] if status == 'Allowed' else AZURE_COLORS['danger']
        
        fig.add_trace(go.Bar(
            x=data['flow_state_name'],
            y=data['flow_count'],
            name=status,
            marker_color=color,
            text=data['flow_count'],
            textposition='auto'
        ))
    
    fig.update_layout(
        title="Flow State Distribution",
        xaxis_title="Flow State",
        yaxis_title="Number of Flows",
        barmode='stack',
        **CHART_THEME['layout']
    )
    
    fig.update_xaxes(**CHART_THEME['xaxis'])
    fig.update_yaxes(**CHART_THEME['yaxis'])
    
    return fig


def create_security_gauge(acceptance_rate: float) -> go.Figure:
    """Create a gauge chart for traffic acceptance rate."""
    fig = go.Figure(go.Indicator(
        mode="gauge+number+delta",
        value=acceptance_rate,
        domain={'x': [0, 1], 'y': [0, 1]},
        title={'text': "Traffic Acceptance Rate"},
        delta={'reference': 95},
        gauge={
            'axis': {'range': [None, 100]},
            'bar': {'color': AZURE_COLORS['primary']},
            'steps': [
                {'range': [0, 50], 'color': AZURE_COLORS['danger']},
                {'range': [50, 80], 'color': AZURE_COLORS['warning']},
                {'range': [80, 100], 'color': AZURE_COLORS['success']}
            ],
            'threshold': {
                'line': {'color': "white", 'width': 4},
                'thickness': 0.75,
                'value': 95
            }
        }
    ))
    
    fig.update_layout(
        height=300,
        **CHART_THEME['layout']
    )
    
    return fig


def create_network_topology(connections: pd.DataFrame, layout_type: str = 'spring') -> go.Figure:
    """Create an interactive network topology visualization."""
    # Create network graph
    G = nx.DiGraph()
    
    # Add edges with weights
    for _, row in connections.iterrows():
        G.add_edge(
            row['src_ip'], 
            row['dest_ip'],
            weight=row['total_bytes'],
            packets=row['total_packets']
        )
    
    # Calculate node sizes based on traffic volume
    node_traffic = {}
    for _, row in connections.iterrows():
        node_traffic[row['src_ip']] = node_traffic.get(row['src_ip'], 0) + row['total_bytes']
        node_traffic[row['dest_ip']] = node_traffic.get(row['dest_ip'], 0) + row['total_bytes']
    
    # Get layout positions
    if layout_type == 'spring':
        pos = nx.spring_layout(G, k=1/len(G.nodes())**0.5, iterations=50)
    elif layout_type == 'circular':
        pos = nx.circular_layout(G)
    else:
        pos = nx.kamada_kawai_layout(G)
    
    # Create edge traces
    edge_traces = []
    for edge in G.edges():
        x0, y0 = pos[edge[0]]
        x1, y1 = pos[edge[1]]
        weight = G[edge[0]][edge[1]]['weight']
        
        edge_trace = go.Scatter(
            x=[x0, x1, None],
            y=[y0, y1, None],
            mode='lines',
            line=dict(
                width=min(weight/1000000, 10),  # Scale line width
                color=AZURE_COLORS['primary']
            ),
            hoverinfo='none',
            showlegend=False
        )
        edge_traces.append(edge_trace)
    
    # Create node trace
    node_x = []
    node_y = []
    node_text = []
    node_size = []
    node_color = []
    
    for node in G.nodes():
        x, y = pos[node]
        node_x.append(x)
        node_y.append(y)
        
        traffic = node_traffic.get(node, 0)
        node_text.append(f"{node}<br>Traffic: {traffic/1024/1024:.2f} MB")
        node_size.append(min(traffic/1000000 + 10, 50))  # Scale node size
        
        # Color based on internal/external
        if node.startswith('100.'):
            node_color.append(AZURE_COLORS['primary'])
        else:
            node_color.append(AZURE_COLORS['secondary'])
    
    node_trace = go.Scatter(
        x=node_x,
        y=node_y,
        mode='markers+text',
        text=[ip.split('.')[-1] for ip in G.nodes()],  # Show last octet
        textposition="top center",
        hovertext=node_text,
        hoverinfo='text',
        marker=dict(
            size=node_size,
            color=node_color,
            line=dict(width=2, color=AZURE_COLORS['light'])
        )
    )
    
    # Create figure
    fig = go.Figure(data=edge_traces + [node_trace])
    
    fig.update_layout(
        title="Network Topology",
        showlegend=False,
        hovermode='closest',
        xaxis=dict(showgrid=False, zeroline=False, showticklabels=False),
        yaxis=dict(showgrid=False, zeroline=False, showticklabels=False),
        **CHART_THEME['layout']
    )
    
    return fig


def create_suspicious_activity_chart(suspicious_data: Dict[str, pd.DataFrame]) -> go.Figure:
    """Create charts for suspicious activity detection."""
    fig = make_subplots(
        rows=2, cols=2,
        subplot_titles=(
            'High Denial Rate Sources',
            'Unusual Port Activity',
            'Potential Port Scans',
            'Traffic Anomalies'
        ),
        specs=[[{'type': 'bar'}, {'type': 'bar'}],
               [{'type': 'bar'}, {'type': 'scatter'}]]
    )
    
    # High denial sources
    if len(suspicious_data['high_denial_sources']) > 0:
        data = suspicious_data['high_denial_sources'].head(10)
        fig.add_trace(
            go.Bar(
                x=data['src_ip'],
                y=data['denial_rate'],
                name='Denial Rate %',
                marker_color=AZURE_COLORS['danger'],
                text=data['denial_rate'].apply(lambda x: f'{x:.1f}%'),
                textposition='auto'
            ),
            row=1, col=1
        )
    
    # Unusual ports
    if len(suspicious_data['unusual_ports']) > 0:
        data = suspicious_data['unusual_ports'].head(10)
        fig.add_trace(
            go.Bar(
                x=data['port'].astype(str),
                y=data['total_bytes'],
                name='Unusual Ports',
                marker_color=AZURE_COLORS['warning'],
                text=data['total_bytes'].apply(lambda x: f'{x/1024:.1f} KB'),
                textposition='auto'
            ),
            row=1, col=2
        )
    
    # Port scans
    if len(suspicious_data['potential_port_scans']) > 0:
        data = suspicious_data['potential_port_scans'].head(10)
        fig.add_trace(
            go.Bar(
                x=data['src_ip'],
                y=data['unique_ports'],
                name='Unique Ports',
                marker_color=AZURE_COLORS['info'],
                text=data['unique_ports'],
                textposition='auto'
            ),
            row=2, col=1
        )
    
    fig.update_layout(
        title="Security Analysis - Suspicious Patterns",
        showlegend=False,
        height=600,
        **CHART_THEME['layout']
    )
    
    fig.update_xaxes(**CHART_THEME['xaxis'])
    fig.update_yaxes(**CHART_THEME['yaxis'])
    
    return fig
