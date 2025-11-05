"""
Azure-inspired theme configuration for NSG Flow Logs Analyzer
"""

# Color palette
COLORS = {
    'primary': '#0078D4',      # Azure Blue
    'secondary': '#40E0D0',    # Turquoise
    'success': '#107C10',      # Green
    'warning': '#FFB900',      # Amber
    'danger': '#D13438',       # Red
    'info': '#5C2D91',         # Purple
    'light': '#F3F2F1',        # Light Gray
    'dark': '#323130',         # Dark Gray
    'background': '#1E1E1E',   # Dark Background
    'surface': '#2D2D30',      # Surface Color
    'border': '#3A3A3A',       # Border Color
    'text': '#FFFFFF',         # White text
    'text_secondary': '#C8C8C8' # Secondary text
}

# Chart theme defaults
CHART_DEFAULTS = {
    'paper_bgcolor': COLORS['background'],
    'plot_bgcolor': COLORS['background'],
    'font': {
        'family': 'Segoe UI, -apple-system, BlinkMacSystemFont, sans-serif',
        'size': 12,
        'color': COLORS['text']
    },
    'colorway': [
        COLORS['primary'],
        COLORS['secondary'],
        COLORS['success'],
        COLORS['warning'],
        COLORS['danger'],
        COLORS['info']
    ],
    'hovermode': 'x unified',
    'hoverlabel': {
        'bgcolor': COLORS['surface'],
        'font_size': 12,
        'font_family': 'Segoe UI, -apple-system, BlinkMacSystemFont, sans-serif'
    }
}

# Grid and axis styling
AXIS_DEFAULTS = {
    'gridcolor': COLORS['border'],
    'linecolor': COLORS['border'],
    'tickfont': {'color': COLORS['text_secondary']},
    'title': {'font': {'color': COLORS['text']}}
}

# Metric card styling
METRIC_STYLE = f"""
    background-color: {COLORS['surface']};
    border: 1px solid {COLORS['border']};
    border-radius: 8px;
    padding: 20px;
    box-shadow: 0 2px 4px rgba(0, 0, 0, 0.2);
"""

# Custom CSS for Streamlit components
STREAMLIT_STYLE = f"""
<style>
    /* Main app background */
    .stApp {{
        background-color: {COLORS['background']};
    }}
    
    /* Sidebar */
    section[data-testid="stSidebar"] {{
        background-color: {COLORS['surface']};
        border-right: 1px solid {COLORS['border']};
    }}
    
    /* Headers */
    h1, h2, h3, h4, h5, h6 {{
        color: {COLORS['primary']} !important;
        font-family: 'Segoe UI', -apple-system, BlinkMacSystemFont, sans-serif;
    }}
    
    /* Metric containers */
    [data-testid="metric-container"] {{
        {METRIC_STYLE}
    }}
    
    /* Metric values */
    [data-testid="metric-container"] > div:nth-child(2) {{
        font-size: 2rem;
        font-weight: 600;
        color: {COLORS['text']};
    }}
    
    /* Metric labels */
    [data-testid="metric-container"] > div:first-child {{
        color: {COLORS['text_secondary']};
        font-size: 0.875rem;
        font-weight: 500;
    }}
    
    /* Metric delta */
    [data-testid="metric-container"] > div:nth-child(3) {{
        font-size: 0.875rem;
    }}
    
    /* Expander */
    .streamlit-expanderHeader {{
        background-color: {COLORS['surface']};
        border: 1px solid {COLORS['border']};
        border-radius: 4px;
        color: {COLORS['text']} !important;
    }}
    
    /* Selectbox */
    .stSelectbox > div > div {{
        background-color: {COLORS['surface']};
        border-color: {COLORS['border']};
        color: {COLORS['text']};
    }}
    
    /* Text input */
    .stTextInput > div > div > input {{
        background-color: {COLORS['surface']};
        border-color: {COLORS['border']};
        color: {COLORS['text']};
    }}
    
    /* Number input */
    .stNumberInput > div > div > input {{
        background-color: {COLORS['surface']};
        border-color: {COLORS['border']};
        color: {COLORS['text']};
    }}
    
    /* Date input */
    .stDateInput > div > div > input {{
        background-color: {COLORS['surface']};
        border-color: {COLORS['border']};
        color: {COLORS['text']};
    }}
    
    /* Slider */
    .stSlider > div > div {{
        background-color: {COLORS['surface']};
    }}
    
    /* Radio buttons */
    .stRadio > div {{
        background-color: {COLORS['surface']};
        padding: 10px;
        border-radius: 4px;
        border: 1px solid {COLORS['border']};
    }}
    
    /* Checkbox */
    .stCheckbox > label > span {{
        color: {COLORS['text']} !important;
    }}
    
    /* Buttons */
    .stButton > button {{
        background-color: {COLORS['primary']};
        color: white;
        border: none;
        border-radius: 4px;
        padding: 0.5rem 1rem;
        font-weight: 500;
        transition: background-color 0.3s;
    }}
    
    .stButton > button:hover {{
        background-color: #106EBE;
    }}
    
    /* Download button */
    .stDownloadButton > button {{
        background-color: {COLORS['success']};
        color: white;
        border: none;
        border-radius: 4px;
        padding: 0.5rem 1rem;
        font-weight: 500;
    }}
    
    .stDownloadButton > button:hover {{
        background-color: #0E5E0E;
    }}
    
    /* Dataframe */
    .dataframe {{
        background-color: {COLORS['surface']} !important;
        color: {COLORS['text']} !important;
    }}
    
    .dataframe thead tr th {{
        background-color: {COLORS['dark']} !important;
        color: {COLORS['text']} !important;
        border-color: {COLORS['border']} !important;
    }}
    
    .dataframe tbody tr {{
        background-color: {COLORS['surface']} !important;
        color: {COLORS['text']} !important;
        border-color: {COLORS['border']} !important;
    }}
    
    .dataframe tbody tr:hover {{
        background-color: {COLORS['dark']} !important;
    }}
    
    /* Info box */
    .stAlert {{
        background-color: {COLORS['surface']};
        border: 1px solid {COLORS['border']};
        color: {COLORS['text']};
    }}
    
    /* Warning box */
    div[data-baseweb="notification"][kind="warning"] {{
        background-color: {COLORS['warning']}22;
        border: 1px solid {COLORS['warning']};
    }}
    
    /* Error box */
    div[data-baseweb="notification"][kind="error"] {{
        background-color: {COLORS['danger']}22;
        border: 1px solid {COLORS['danger']};
    }}
    
    /* Success box */
    div[data-baseweb="notification"][kind="success"] {{
        background-color: {COLORS['success']}22;
        border: 1px solid {COLORS['success']};
    }}
    
    /* Tabs */
    .stTabs [data-baseweb="tab-list"] {{
        background-color: {COLORS['surface']};
        border-bottom: 1px solid {COLORS['border']};
    }}
    
    .stTabs [data-baseweb="tab"] {{
        color: {COLORS['text_secondary']};
        background-color: transparent;
    }}
    
    .stTabs [aria-selected="true"] {{
        color: {COLORS['primary']} !important;
        border-bottom: 2px solid {COLORS['primary']};
    }}
    
    /* Markdown text */
    .markdown-text-container {{
        color: {COLORS['text']};
    }}
    
    /* Code blocks */
    code {{
        background-color: {COLORS['surface']};
        border: 1px solid {COLORS['border']};
        border-radius: 4px;
        padding: 2px 4px;
        color: {COLORS['secondary']};
    }}
    
    pre {{
        background-color: {COLORS['surface']};
        border: 1px solid {COLORS['border']};
        border-radius: 4px;
        padding: 1rem;
        color: {COLORS['text']};
    }}
    
    /* Horizontal rule */
    hr {{
        border-color: {COLORS['border']};
    }}
    
    /* Links */
    a {{
        color: {COLORS['primary']};
    }}
    
    a:hover {{
        color: {COLORS['secondary']};
    }}
    
    /* Plotly toolbar */
    .modebar {{
        background-color: {COLORS['surface']} !important;
    }}
    
    .modebar-btn {{
        color: {COLORS['text_secondary']} !important;
    }}
    
    .modebar-btn:hover {{
        color: {COLORS['text']} !important;
    }}
    
    /* Custom scrollbar */
    ::-webkit-scrollbar {{
        width: 10px;
        height: 10px;
    }}
    
    ::-webkit-scrollbar-track {{
        background: {COLORS['background']};
    }}
    
    ::-webkit-scrollbar-thumb {{
        background: {COLORS['border']};
        border-radius: 5px;
    }}
    
    ::-webkit-scrollbar-thumb:hover {{
        background: {COLORS['dark']};
    }}
</style>
"""

def apply_theme():
    """Returns the custom CSS to be injected into Streamlit app"""
    return STREAMLIT_STYLE
