# dashboard/app.py
import dash
from dash import dcc, html, Input, Output, State
import dash_bootstrap_components as dbc
import plotly.graph_objs as go
import plotly.express as px
import pandas as pd
import numpy as np
from datetime import datetime, timedelta
import random

# Initialize Dash app with dark theme
app = dash.Dash(__name__, external_stylesheets=[dbc.themes.CYBORG])
app.title = "Smart City V2X Control Center"

# Load or generate data
def load_data():
    """Load all data sources"""
    try:
        traffic_df = pd.read_csv('../data_generation/generated_data/traffic_flow.csv')
        accident_df = pd.read_csv('../data_generation/generated_data/accidents.csv')
        air_quality_df = pd.read_csv('../data_generation/generated_data/air_quality.csv')
    except:
        # Generate if files don't exist
        traffic_df = generate_sample_traffic()
        accident_df = generate_sample_accidents()
        air_quality_df = generate_sample_air_quality()
    
    return traffic_df, accident_df, air_quality_df

def generate_sample_traffic():
    """Generate sample traffic data"""
    now = datetime.now()
    data = []
    for i in range(100):
        data.append({
            'timestamp': now - timedelta(minutes=i*5),
            'intersection_id': f'INT_{random.randint(1, 10)}',
            'vehicle_count': random.randint(200, 1000),
            'average_speed_kmh': random.uniform(15, 60),
            'congestion_level': random.choice(['Low', 'Medium', 'High']),
            'queue_length_m': random.uniform(0, 150),
            'waiting_time_s': random.uniform(0, 120)
        })
    return pd.DataFrame(data)

def generate_sample_accidents():
    """Generate sample accident data"""
    data = []
    for i in range(20):
        data.append({
            'incident_id': f'INC_{i+1:04d}',
            'timestamp': datetime.now() - timedelta(hours=random.randint(0, 48)),
            'location': f'Junction_{random.randint(1, 50)}',
            'latitude': 40.7128 + random.uniform(-0.05, 0.05),
            'longitude': -74.0060 + random.uniform(-0.05, 0.05),
            'incident_type': random.choice(['Collision', 'Breakdown', 'Hazard']),
            'severity': random.choice(['Minor', 'Moderate', 'Severe']),
            'vehicles_involved': random.randint(1, 4)
        })
    return pd.DataFrame(data)

def generate_sample_air_quality():
    """Generate sample air quality data"""
    now = datetime.now()
    data = []
    for i in range(96):  # 24 hours, 15-min intervals
        hour = (now - timedelta(minutes=i*15)).hour
        rush_hour = 7 <= hour <= 9 or 17 <= hour <= 19
        
        data.append({
            'timestamp': now - timedelta(minutes=i*15),
            'rsu_id': 'RSU_0',
            'pm25_ugm3': (55 if rush_hour else 35) + random.uniform(-10, 15),
            'pm10_ugm3': (75 if rush_hour else 50) + random.uniform(-15, 20),
            'no2_ppb': random.uniform(20, 80),
            'co_ppm': random.uniform(0.5, 3.0)
        })
    return pd.DataFrame(data)

# Initial data load
traffic_df, accident_df, air_quality_df = load_data()

# KPI Cards Component
def create_kpi_card(title, value, subtitle, icon, color):
    """Create a KPI card"""
    return dbc.Card([
        dbc.CardBody([
            html.Div([
                html.Div([
                    html.I(className=f"fas fa-{icon} fa-2x", style={'color': color}),
                ], style={'display': 'inline-block', 'marginRight': '15px'}),
                html.Div([
                    html.H4(value, style={'margin': '0', 'color': color}),
                    html.P(title, style={'margin': '0', 'fontSize': '14px'}),
                    html.Small(subtitle, style={'color': '#888'})
                ], style={'display': 'inline-block', 'verticalAlign': 'top'})
            ])
        ])
    ], style={'marginBottom': '10px', 'backgroundColor': '#1a1a1a'})

# Live Map Component
def create_traffic_map():
    """Create traffic map with incidents"""
    fig = go.Figure()
    
    # Add accident markers
    fig.add_trace(go.Scattermapbox(
        lat=accident_df['latitude'],
        lon=accident_df['longitude'],
        mode='markers',
        marker=dict(size=15, color='red'),
        text=accident_df['incident_type'],
        name='Incidents',
        hovertemplate='<b>%{text}</b><br>Lat: %{lat}<br>Lon: %{lon}<extra></extra>'
    ))
    
    # Add RSU locations (simulated)
    rsu_lats = [40.7128 + random.uniform(-0.05, 0.05) for _ in range(10)]
    rsu_lons = [-74.0060 + random.uniform(-0.05, 0.05) for _ in range(10)]
    
    fig.add_trace(go.Scattermapbox(
        lat=rsu_lats,
        lon=rsu_lons,
        mode='markers',
        marker=dict(size=12, color='cyan', symbol='square'),
        text=['RSU_' + str(i) for i in range(10)],
        name='RSUs',
        hovertemplate='<b>%{text}</b><br>Coverage: 300m<extra></extra>'
    ))
    
    fig.update_layout(
        mapbox=dict(
            style="carto-darkmatter",
            center=dict(lat=40.7128, lon=-74.0060),
            zoom=12
        ),
        showlegend=True,
        height=400,
        margin=dict(l=0, r=0, t=0, b=0),
        paper_bgcolor='#1a1a1a',
        font=dict(color='white')
    )
    
    return fig

# Traffic Flow Chart
def create_traffic_flow_chart():
    """Create traffic flow time series"""
    traffic_recent = traffic_df.sort_values('timestamp').tail(50)
    
    fig = px.line(
        traffic_recent,
        x='timestamp',
        y='vehicle_count',
        color='intersection_id',
        title='Real-Time Traffic Flow',
        labels={'vehicle_count': 'Vehicles/5min', 'timestamp': 'Time'}
    )
    
    fig.update_layout(
        paper_bgcolor='#1a1a1a',
        plot_bgcolor='#1a1a1a',
        font=dict(color='white'),
        height=300,
        margin=dict(l=40, r=20, t=40, b=40)
    )
    
    return fig

# Congestion Heatmap
def create_congestion_heatmap():
    """Create congestion level heatmap"""
    pivot = traffic_df.pivot_table(
        values='vehicle_count',
        index='intersection_id',
        aggfunc='mean'
    ).reset_index()
    
    fig = px.bar(
        pivot,
        x='intersection_id',
        y='vehicle_count',
        title='Congestion by Intersection',
        color='vehicle_count',
        color_continuous_scale='Reds'
    )
    
    fig.update_layout(
        paper_bgcolor='#1a1a1a',
        plot_bgcolor='#1a1a1a',
        font=dict(color='white'),
        height=300,
        margin=dict(l=40, r=20, t=40, b=40)
    )
    
    return fig

# Air Quality Chart
def create_air_quality_chart():
    """Create air quality time series"""
    air_recent = air_quality_df.sort_values('timestamp').tail(50)
    
    fig = go.Figure()
    fig.add_trace(go.Scatter(
        x=air_recent['timestamp'],
        y=air_recent['pm25_ugm3'],
        mode='lines',
        name='PM2.5',
        line=dict(color='orange')
    ))
    
    # Add WHO guideline
    fig.add_hline(y=25, line_dash="dash", line_color="red", 
                  annotation_text="WHO Guideline")
    
    fig.update_layout(
        title='Air Quality (PM2.5)',
        xaxis_title='Time',
        yaxis_title='PM2.5 (μg/m³)',
        paper_bgcolor='#1a1a1a',
        plot_bgcolor='#1a1a1a',
        font=dict(color='white'),
        height=300,
        margin=dict(l=40, r=20, t=40, b=40)
    )
    
    return fig

# Incident Severity Pie Chart
def create_incident_chart():
    """Create incident severity distribution"""
    severity_counts = accident_df['severity'].value_counts()
    
    fig = px.pie(
        values=severity_counts.values,
        names=severity_counts.index,
        title='Incident Severity Distribution',
        color_discrete_sequence=['#28a745', '#ffc107', '#dc3545']
    )
    
    fig.update_layout(
        paper_bgcolor='#1a1a1a',
        font=dict(color='white'),
        height=300,
        margin=dict(l=20, r=20, t=40, b=20)
    )
    
    return fig

# V2X Communication Stats
def create_v2x_stats():
    """Create V2X communication statistics"""
    stats = {
        'V2V Messages': random.randint(5000, 8000),
        'V2I Messages': random.randint(3000, 5000),
        'CAM Sent': random.randint(10000, 15000),
        'DENM Sent': random.randint(100, 500)
    }
    
    fig = go.Figure(data=[
        go.Bar(
            x=list(stats.keys()),
            y=list(stats.values()),
            marker_color=['#17a2b8', '#28a745', '#ffc107', '#dc3545']
        )
    ])
    
    fig.update_layout(
        title='V2X Communication Statistics',
        paper_bgcolor='#1a1a1a',
        plot_bgcolor='#1a1a1a',
        font=dict(color='white'),
        height=300,
        margin=dict(l=40, r=20, t=40, b=40)
    )
    
    return fig

# Alerts Panel
def create_alerts_panel():
    """Create live alerts"""
    alerts = [
        {'time': '13:45:22', 'type': 'ACCIDENT', 'msg': 'Collision detected at Junction_23', 'severity': 'danger'},
        {'time': '13:44:15', 'type': 'CONGESTION', 'msg': 'Heavy traffic on INT_5', 'severity': 'warning'},
        {'time': '13:43:08', 'type': 'EMERGENCY', 'msg': 'Emergency vehicle en route to Junction_45', 'severity': 'info'},
        {'time': '13:42:01', 'type': 'AIR_QUALITY', 'msg': 'PM2.5 levels above normal near RSU_0', 'severity': 'warning'},
        {'time': '13:40:55', 'type': 'V2X', 'msg': 'High packet loss detected in Sector B', 'severity': 'secondary'}
    ]
    
    alert_items = []
    for alert in alerts:
        color_map = {
            'danger': '#dc3545',
            'warning': '#ffc107',
            'info': '#17a2b8',
            'secondary': '#6c757d'
        }
        
        alert_items.append(
            dbc.Alert([
                html.Strong(f"[{alert['time']}] {alert['type']}: "),
                alert['msg']
            ], color=alert['severity'], style={'marginBottom': '5px', 'padding': '8px'})
        )
    
    return html.Div(alert_items)

# Main Layout
app.layout = dbc.Container([
    # Header
    dbc.Row([
        dbc.Col([
            html.H1([
                html.I(className="fas fa-city", style={'marginRight': '15px'}),
                "Smart City V2X Control Center"
            ], style={'color': '#00d9ff', 'marginTop': '20px'}),
            html.P("Real-Time Traffic Management & V2X Communication System", 
                   style={'color': '#888'})
        ])
    ]),
    
    html.Hr(style={'borderColor': '#444'}),
    
    # KPI Cards Row
    dbc.Row([
        dbc.Col(create_kpi_card(
            "Active Vehicles", 
            f"{traffic_df['vehicle_count'].sum():,}", 
            "Last 24 hours",
            "car",
            "#00d9ff"
        ), width=3),
        dbc.Col(create_kpi_card(
            "Active Incidents",
            f"{len(accident_df)}",
            "Currently active",
            "exclamation-triangle",
            "#dc3545"
        ), width=3),
        dbc.Col(create_kpi_card(
            "Avg Speed",
            f"{traffic_df['average_speed_kmh'].mean():.1f} km/h",
            "Network average",
            "tachometer-alt",
            "#28a745"
        ), width=3),
        dbc.Col(create_kpi_card(
            "RSUs Online",
            "10/10",
            "100% operational",
            "broadcast-tower",
            "#ffc107"
        ), width=3)
    ], style={'marginBottom': '20px'}),
    
    # Main Content: Map + Alerts
    dbc.Row([
        dbc.Col([
            dbc.Card([
                dbc.CardHeader(html.H5([
                    html.I(className="fas fa-map-marked-alt", style={'marginRight': '10px'}),
                    "Live Traffic Map"
                ])),
                dbc.CardBody([
                    dcc.Graph(
                        id='traffic-map',
                        figure=create_traffic_map(),
                        config={'displayModeBar': False}
                    )
                ])
            ], style={'backgroundColor': '#1a1a1a'})
        ], width=8),
        
        dbc.Col([
            dbc.Card([
                dbc.CardHeader(html.H5([
                    html.I(className="fas fa-bell", style={'marginRight': '10px'}),
                    "Live Alerts"
                ])),
                dbc.CardBody(
                    id='alerts-panel',
                    style={'maxHeight': '400px', 'overflowY': 'auto'}
                )
            ], style={'backgroundColor': '#1a1a1a'})
        ], width=4)
    ], style={'marginBottom': '20px'}),
    
    # Charts Row 1
    dbc.Row([
        dbc.Col([
            dbc.Card([
                dbc.CardBody([
                    dcc.Graph(
                        id='traffic-flow-chart',
                        figure=create_traffic_flow_chart(),
                        config={'displayModeBar': False}
                    )
                ])
            ], style={'backgroundColor': '#1a1a1a'})
        ], width=6),
        
        dbc.Col([
            dbc.Card([
                dbc.CardBody([
                    dcc.Graph(
                        id='congestion-heatmap',
                        figure=create_congestion_heatmap(),
                        config={'displayModeBar': False}
                    )
                ])
            ], style={'backgroundColor': '#1a1a1a'})
        ], width=6)
    ], style={'marginBottom': '20px'}),
    
    # Charts Row 2
    dbc.Row([
        dbc.Col([
            dbc.Card([
                dbc.CardBody([
                    dcc.Graph(
                        id='air-quality-chart',
                        figure=create_air_quality_chart(),
                        config={'displayModeBar': False}
                    )
                ])
            ], style={'backgroundColor': '#1a1a1a'})
        ], width=4),
        
        dbc.Col([
            dbc.Card([
                dbc.CardBody([
                    dcc.Graph(
                        id='incident-chart',
                        figure=create_incident_chart(),
                        config={'displayModeBar': False}
                    )
                ])
            ], style={'backgroundColor': '#1a1a1a'})
        ], width=4),
        
        dbc.Col([
            dbc.Card([
                dbc.CardBody([
                    dcc.Graph(
                        id='v2x-stats',
                        figure=create_v2x_stats(),
                        config={'displayModeBar': False}
                    )
                ])
            ], style={'backgroundColor': '#1a1a1a'})
        ], width=4)
    ], style={'marginBottom': '20px'}),
    
    # NS-3 Communication Status
    dbc.Row([
        dbc.Col([
            dbc.Card([
                dbc.CardHeader(html.H5([
                    html.I(className="fas fa-signal", style={'marginRight': '10px'}),
                    "NS-3 V2X Communication Status"
                ])),
                dbc.CardBody([
                    html.Div([
                        dbc.Badge("802.11p Active", color="success", className="me-2"),
                        dbc.Badge("Avg Latency: 12.5ms", color="info", className="me-2"),
                        dbc.Badge("Packet Loss: 2.3%", color="warning", className="me-2"),
                        dbc.Badge("Throughput: 4.8 Mbps", color="primary"),
                    ]),
                    html.Hr(),
                    html.P([
                        html.Strong("V2V Connections: "),
                        f"{random.randint(150, 250)} active"
                    ], style={'marginBottom': '5px'}),
                    html.P([
                        html.Strong("V2I Connections: "),
                        f"{random.randint(80, 120)} active"
                    ], style={'marginBottom': '5px'}),
                    html.P([
                        html.Strong("CAM Frequency: "),
                        "10 Hz"
                    ], style={'marginBottom': '5px'}),
                    html.P([
                        html.Strong("DENM Active: "),
                        f"{random.randint(5, 15)} warnings"
                    ])
                ])
            ], style={'backgroundColor': '#1a1a1a'})
        ])
    ], style={'marginBottom': '20px'}),
    
    # Auto-refresh interval
    dcc.Interval(
        id='interval-component',
        interval=5*1000,  # Update every 5 seconds
        n_intervals=0
    ),
    
    # Footer
    html.Hr(style={'borderColor': '#444'}),
    html.P([
        "🔥 Powered by SUMO + NS-3 V2X Simulation | ",
        html.Span("● Live", style={'color': '#28a745'}),
        f" | Last Updated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}"
    ], style={'textAlign': 'center', 'color': '#888', 'marginBottom': '20px'})
    
], fluid=True, style={'backgroundColor': '#0d0d0d', 'minHeight': '100vh', 'padding': '20px'})

# Callbacks for real-time updates
@app.callback(
    Output('alerts-panel', 'children'),
    Input('interval-component', 'n_intervals')
)
def update_alerts(n):
    return create_alerts_panel()

@app.callback(
    Output('traffic-flow-chart', 'figure'),
    Input('interval-component', 'n_intervals')
)
def update_traffic_flow(n):
    return create_traffic_flow_chart()

@app.callback(
    Output('v2x-stats', 'figure'),
    Input('interval-component', 'n_intervals')
)
def update_v2x_stats(n):
    return create_v2x_stats()

# Run the app
if __name__ == '__main__':
    print("🚀 Starting Smart City V2X Dashboard...")
    print("📊 Dashboard available at: http://localhost:8050")
    print("🔥 Features: Real-time traffic, V2X comms, incidents, air quality")
    app.run(debug=True, host='0.0.0.0', port=8050)