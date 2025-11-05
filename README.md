# NSG Flow Logs Analyzer

A comprehensive Streamlit application for visualizing and analyzing Azure Network Security Group (NSG) Flow Logs with interactive charts and advanced filtering capabilities.

## Features

### 🏠 Overview Dashboard
- Key metrics display (total flows, acceptance rate, data volume)
- Time range analysis
- Quick insights and statistics

### 📊 Traffic Analysis
- Time series visualization of network traffic
- Top talkers identification (source and destination IPs)
- Port and protocol distribution analysis
- Traffic patterns by hour
- Internal vs external traffic breakdown

### 🛡️ Security Dashboard
- Real-time security metrics and gauges
- Flow state distribution analysis
- Suspicious activity detection
- High denial rate sources identification
- Potential port scanning detection
- Security rules effectiveness analysis

### 🌐 Network Topology
- Interactive network graph visualization
- Connection flow mapping
- Network community detection
- Configurable layout algorithms
- Traffic volume-based node sizing

### 📋 Flow Details
- Advanced filtering and search
- Detailed flow records table
- Export capabilities (CSV)
- Quick statistics and summaries

## Installation

1. Clone the repository:
```bash
git clone <repository-url>
cd nsgflowlogs-app
```

2. Install dependencies:
```bash
pip install -r requirements.txt
```

## Usage

1. Place your NSG flow logs CSV file as `data.csv` in the project root directory.

2. Run the application:
```bash
streamlit run app.py
```

3. Open your browser and navigate to `http://localhost:8501`

## Data Format

The application expects NSG flow logs in CSV format with the following columns:
- time, system_id, mac_address, category, resource_id, operation_name, version
- rule, mac, timestamp, src_ip, dest_ip, src_port, dest_port
- protocol, traffic_flow, traffic_accepted, flow_state
- packets, bytes, more_packets, more_bytes

## Architecture

```
├── app.py                    # Main application entry
├── requirements.txt          # Python dependencies
├── config/
│   └── theme.py             # Azure-inspired theme configuration
├── utils/
│   ├── data_processor.py    # Data processing functions
│   └── chart_builder.py     # Chart creation utilities
├── pages/
│   ├── traffic_analysis.py  # Traffic visualization page
│   ├── security_dashboard.py # Security insights page
│   ├── network_topology.py  # Network graph page
│   └── flow_details.py      # Detailed flow table page
└── assets/
    └── style.css            # Custom CSS styles
```

## Key Technologies

- **Streamlit**: Web application framework
- **Plotly**: Interactive charting library
- **Pandas**: Data manipulation and analysis
- **NetworkX**: Network graph analysis
- **Python-dateutil**: Date/time handling

## Performance Features

- Data caching with `@st.cache_data` decorator
- Efficient data aggregation functions
- Pagination for large datasets
- Lazy loading capabilities

## Future Enhancements (Phase 2)

- Databricks integration for real-time data streaming
- WebSocket support for live updates
- Advanced machine learning-based anomaly detection
- Custom alerting and notification system
- API endpoints for external integration

## Contributing

Feel free to submit issues, fork the repository, and create pull requests for any improvements.

## License

This project is licensed under the MIT License.
