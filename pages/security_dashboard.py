import streamlit as st
import pandas as pd
from utils.data_processor import (
    get_flow_state_distribution, detect_suspicious_patterns,
    filter_dataframe, get_security_metrics
)
from utils.chart_builder import (
    create_flow_state_chart, create_security_gauge,
    create_suspicious_activity_chart, AZURE_COLORS
)
import plotly.graph_objects as go


def show_security_dashboard(df: pd.DataFrame, overall_metrics: dict):
    """Display security dashboard page."""
    st.title("🛡️ Security Dashboard")
    st.markdown("Monitor security metrics, detect anomalies, and analyze traffic patterns.")
    st.markdown("---")
    
    # Security overview metrics
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        acceptance_rate = overall_metrics['acceptance_rate']
        color = "🟢" if acceptance_rate >= 95 else "🟡" if acceptance_rate >= 80 else "🔴"
        st.metric(
            label=f"{color} Acceptance Rate",
            value=f"{acceptance_rate:.1f}%",
            delta=f"{acceptance_rate - 95:.1f}% from target"
        )
    
    with col2:
        denial_rate = overall_metrics['denial_rate']
        color = "🟢" if denial_rate <= 5 else "🟡" if denial_rate <= 20 else "🔴"
        st.metric(
            label=f"{color} Denial Rate",
            value=f"{denial_rate:.1f}%",
            delta=f"{denial_rate - 5:.1f}% from baseline"
        )
    
    with col3:
        denied_flows = overall_metrics['denied_flows']
        st.metric(
            label="🚫 Blocked Attempts",
            value=f"{denied_flows:,}"
        )
    
    with col4:
        # Calculate potential threats
        suspicious = detect_suspicious_patterns(df)
        threat_count = len(suspicious['high_denial_sources']) + len(suspicious['potential_port_scans'])
        color = "🔴" if threat_count > 10 else "🟡" if threat_count > 5 else "🟢"
        st.metric(
            label=f"{color} Potential Threats",
            value=f"{threat_count}"
        )
    
    # Time range filter
    st.markdown("---")
    
    with st.expander("🔍 Security Filters", expanded=True):
        col1, col2, col3 = st.columns(3)
        
        with col1:
            time_range = st.date_input(
                "Date Range",
                value=(df['datetime'].min().date(), df['datetime'].max().date()),
                min_value=df['datetime'].min().date(),
                max_value=df['datetime'].max().date(),
                key="security_date_range"
            )
        
        with col2:
            min_denial_rate = st.slider(
                "Min Denial Rate %",
                0, 100, 0,
                help="Filter for sources with denial rate above this threshold",
                key="min_denial_rate"
            )
        
        with col3:
            show_denied_only = st.checkbox(
                "Show Denied Traffic Only",
                value=False,
                key="show_denied_only"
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
    
    if show_denied_only:
        filtered_df = filtered_df[filtered_df['traffic_accepted'] == 'D']
    
    # Recalculate metrics for filtered data
    filtered_metrics = get_security_metrics(filtered_df)
    
    # Security gauges
    st.markdown("---")
    st.subheader("📊 Security Metrics")
    
    col1, col2, col3 = st.columns(3)
    
    with col1:
        gauge = create_security_gauge(filtered_metrics['acceptance_rate'])
        st.plotly_chart(gauge, use_container_width=True)
    
    with col2:
        # Create custom gauge for threat level
        threat_level = min(100, threat_count * 10)  # Scale threats to percentage
        
        threat_gauge = go.Figure(go.Indicator(
            mode="gauge+number",
            value=threat_level,
            domain={'x': [0, 1], 'y': [0, 1]},
            title={'text': "Threat Level"},
            gauge={
                'axis': {'range': [None, 100]},
                'bar': {'color': AZURE_COLORS['warning']},
                'steps': [
                    {'range': [0, 30], 'color': AZURE_COLORS['success']},
                    {'range': [30, 70], 'color': AZURE_COLORS['warning']},
                    {'range': [70, 100], 'color': AZURE_COLORS['danger']}
                ],
                'threshold': {
                    'line': {'color': "white", 'width': 4},
                    'thickness': 0.75,
                    'value': 50
                }
            }
        ))
        
        threat_gauge.update_layout(
            height=300,
            paper_bgcolor=AZURE_COLORS['background'],
            font={'color': AZURE_COLORS['text']}
        )
        
        st.plotly_chart(threat_gauge, use_container_width=True)
    
    with col3:
        # Flow states distribution
        flow_states = get_flow_state_distribution(filtered_df)
        flow_chart = create_flow_state_chart(flow_states)
        st.plotly_chart(flow_chart, use_container_width=True)
    
    # Suspicious activity detection
    st.markdown("---")
    st.subheader("🚨 Suspicious Activity Detection")
    
    suspicious_patterns = detect_suspicious_patterns(filtered_df)
    
    # Display suspicious activity charts
    suspicious_chart = create_suspicious_activity_chart(suspicious_patterns)
    st.plotly_chart(suspicious_chart, use_container_width=True)
    
    # Detailed suspicious activity tables
    st.markdown("---")
    
    col1, col2 = st.columns(2)
    
    with col1:
        st.subheader("🔍 High Denial Rate Sources")
        
        if min_denial_rate > 0:
            high_denial = suspicious_patterns['high_denial_sources']
            high_denial = high_denial[high_denial['denial_rate'] >= min_denial_rate]
        else:
            high_denial = suspicious_patterns['high_denial_sources']
        
        if len(high_denial) > 0:
            st.dataframe(
                high_denial[['src_ip', 'denied_flows', 'total_flows', 'denial_rate']].round(2),
                use_container_width=True,
                height=300
            )
        else:
            st.info("No sources with high denial rates detected.")
    
    with col2:
        st.subheader("🔍 Potential Port Scans")
        
        port_scans = suspicious_patterns['potential_port_scans']
        
        if len(port_scans) > 0:
            st.dataframe(
                port_scans[['src_ip', 'unique_ports', 'unique_destinations', 'denied_attempts']],
                use_container_width=True,
                height=300
            )
        else:
            st.info("No potential port scanning activity detected.")
    
    # Security rules effectiveness
    st.markdown("---")
    st.subheader("📋 Security Rules Analysis")
    
    # Analyze rules
    rule_analysis = df.groupby('rule').agg({
        'traffic_accepted': lambda x: (x == 'A').sum(),
        'src_ip': 'count',  # Use a different column for counting
        'total_bytes': 'sum'
    }).reset_index()
    
    rule_analysis.columns = ['rule', 'allowed_flows', 'total_flows', 'total_bytes']
    rule_analysis['denied_flows'] = rule_analysis['total_flows'] - rule_analysis['allowed_flows']
    rule_analysis['acceptance_rate'] = (rule_analysis['allowed_flows'] / rule_analysis['total_flows'] * 100).round(2)
    
    # Clean rule names for display
    rule_analysis['rule_short'] = rule_analysis['rule'].apply(
        lambda x: x.split('_')[-1] if '_' in x else x
    )
    
    # Create rule effectiveness chart
    fig = go.Figure()
    
    fig.add_trace(go.Bar(
        x=rule_analysis['rule_short'],
        y=rule_analysis['allowed_flows'],
        name='Allowed',
        marker_color=AZURE_COLORS['success']
    ))
    
    fig.add_trace(go.Bar(
        x=rule_analysis['rule_short'],
        y=rule_analysis['denied_flows'],
        name='Denied',
        marker_color=AZURE_COLORS['danger']
    ))
    
    fig.update_layout(
        title="Security Rules Effectiveness",
        xaxis_title="Rule",
        yaxis_title="Number of Flows",
        barmode='stack',
        height=400,
        paper_bgcolor=AZURE_COLORS['background'],
        plot_bgcolor=AZURE_COLORS['background'],
        font={'color': AZURE_COLORS['text']},
        xaxis={'tickangle': -45}
    )
    
    st.plotly_chart(fig, use_container_width=True)
    
    # Unusual ports activity
    st.markdown("---")
    st.subheader("⚠️ Unusual Port Activity")
    
    unusual_ports = suspicious_patterns['unusual_ports']
    
    if len(unusual_ports) > 0:
        col1, col2 = st.columns([2, 1])
        
        with col1:
            # Create bubble chart for unusual ports
            fig = go.Figure()
            
            fig.add_trace(go.Scatter(
                x=unusual_ports['unique_sources'],
                y=unusual_ports['unique_destinations'],
                mode='markers+text',
                marker=dict(
                    size=unusual_ports['total_bytes'] / 100000,  # Scale for visibility
                    color=unusual_ports['total_bytes'],
                    colorscale='Reds',
                    showscale=True,
                    colorbar=dict(title="Total Bytes")
                ),
                text=unusual_ports['port'].astype(str),
                textposition="top center",
                hovertemplate="Port: %{text}<br>" +
                             "Sources: %{x}<br>" +
                             "Destinations: %{y}<br>" +
                             "Total Bytes: %{marker.color}<br>" +
                             "<extra></extra>"
            ))
            
            fig.update_layout(
                title="Unusual Port Activity Analysis",
                xaxis_title="Unique Sources",
                yaxis_title="Unique Destinations",
                height=400,
                paper_bgcolor=AZURE_COLORS['background'],
                plot_bgcolor=AZURE_COLORS['background'],
                font={'color': AZURE_COLORS['text']}
            )
            
            st.plotly_chart(fig, use_container_width=True)
        
        with col2:
            st.markdown("**Top Unusual Ports**")
            st.dataframe(
                unusual_ports[['port', 'total_bytes', 'unique_sources']].head(10),
                use_container_width=True
            )
    else:
        st.info("No unusual port activity detected.")
    
    # Export security report
    st.markdown("---")
    
    with st.expander("📥 Export Security Report"):
        # Prepare security report data
        report_data = {
            'Report Date': pd.Timestamp.now().strftime('%Y-%m-%d %H:%M:%S'),
            'Time Range': f"{time_range[0]} to {time_range[1]}" if len(time_range) == 2 else "All data",
            'Total Flows': filtered_metrics['total_flows'],
            'Acceptance Rate': f"{filtered_metrics['acceptance_rate']:.2f}%",
            'Denial Rate': f"{filtered_metrics['denial_rate']:.2f}%",
            'Denied Flows': filtered_metrics['denied_flows'],
            'High Denial Sources': len(suspicious_patterns['high_denial_sources']),
            'Potential Port Scans': len(suspicious_patterns['potential_port_scans']),
            'Unusual Ports Detected': len(suspicious_patterns['unusual_ports'])
        }
        
        report_df = pd.DataFrame([report_data]).T.reset_index()
        report_df.columns = ['Metric', 'Value']
        
        col1, col2 = st.columns(2)
        
        with col1:
            st.download_button(
                label="Download Security Report",
                data=report_df.to_csv(index=False),
                file_name="security_report.csv",
                mime="text/csv"
            )
        
        with col2:
            # Export suspicious IPs
            all_suspicious_ips = set()
            all_suspicious_ips.update(suspicious_patterns['high_denial_sources']['src_ip'].tolist())
            all_suspicious_ips.update(suspicious_patterns['potential_port_scans']['src_ip'].tolist())
            
            if all_suspicious_ips:
                suspicious_ips_df = pd.DataFrame({'suspicious_ip': list(all_suspicious_ips)})
                st.download_button(
                    label="Download Suspicious IPs",
                    data=suspicious_ips_df.to_csv(index=False),
                    file_name="suspicious_ips.csv",
                    mime="text/csv"
                )
