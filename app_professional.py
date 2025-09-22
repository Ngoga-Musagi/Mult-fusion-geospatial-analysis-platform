"""
Multi-fusion Geospatial Analytics Platform - Professional Next.js Style
Modern, professional dashboard with sophisticated UI/UX
"""
import dash
from dash import dcc, html, Input, Output, State, callback_context
import dash_bootstrap_components as dbc
import plotly.graph_objs as go
import plotly.express as px
import pandas as pd
import numpy as np
import base64
import io
import os
import json
import tempfile
from typing import Dict, List, Optional
import logging

# Set up logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Initialize Dash app with modern theme
app = dash.Dash(__name__, external_stylesheets=[
    dbc.themes.BOOTSTRAP,
    "https://cdnjs.cloudflare.com/ajax/libs/font-awesome/6.4.0/css/all.min.css",
    "https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700&display=swap"
])
app.title = "Multi-fusion Geospatial Analytics Platform"

# Global variables for storing data
uploaded_files = {
    'sentinel2': None,
    'hyperspectral': None,
    'drone': None
}

# Custom CSS for professional styling
app.index_string = '''
<!DOCTYPE html>
<html>
    <head>
        {%metas%}
        <title>{%title%}</title>
        {%favicon%}
        {%css%}
        <style>
            * {
                font-family: 'Inter', -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif;
            }
            
            body {
                background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
                margin: 0;
                padding: 0;
                min-height: 100vh;
            }
            
            .main-container {
                background: rgba(255, 255, 255, 0.95);
                backdrop-filter: blur(20px);
                border-radius: 20px;
                margin: 20px;
                box-shadow: 0 25px 50px rgba(0, 0, 0, 0.15);
                overflow: hidden;
            }
            
            .glass-card {
                background: rgba(255, 255, 255, 0.9);
                backdrop-filter: blur(20px);
                border: 1px solid rgba(255, 255, 255, 0.2);
                border-radius: 16px;
                box-shadow: 0 8px 32px rgba(0, 0, 0, 0.1);
            }
            
            .upload-zone {
                background: linear-gradient(135deg, rgba(255, 255, 255, 0.9) 0%, rgba(255, 255, 255, 0.7) 100%);
                border: 2px dashed #e2e8f0;
                border-radius: 12px;
                transition: all 0.3s ease;
                cursor: pointer;
            }
            
            .upload-zone:hover {
                border-color: #667eea;
                background: linear-gradient(135deg, rgba(102, 126, 234, 0.1) 0%, rgba(118, 75, 162, 0.1) 100%);
                transform: translateY(-2px);
            }
            
            .metric-card {
                background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
                color: white;
                border-radius: 16px;
                padding: 24px;
                text-align: center;
                box-shadow: 0 10px 25px rgba(102, 126, 234, 0.3);
                transition: transform 0.3s ease;
            }
            
            .metric-card:hover {
                transform: translateY(-5px);
            }
            
            .btn-modern {
                background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
                border: none;
                border-radius: 12px;
                padding: 12px 24px;
                font-weight: 600;
                color: white;
                transition: all 0.3s ease;
                box-shadow: 0 4px 15px rgba(102, 126, 234, 0.3);
            }
            
            .btn-modern:hover {
                transform: translateY(-2px);
                box-shadow: 0 8px 25px rgba(102, 126, 234, 0.4);
                color: white;
            }
            
            .status-indicator {
                width: 12px;
                height: 12px;
                border-radius: 50%;
                display: inline-block;
                margin-right: 8px;
            }
            
            .status-online { background: #10b981; }
            .status-processing { background: #f59e0b; }
            .status-offline { background: #ef4444; }
            
            .sidebar {
                background: linear-gradient(180deg, rgba(255, 255, 255, 0.95) 0%, rgba(255, 255, 255, 0.8) 100%);
                backdrop-filter: blur(20px);
                border-right: 1px solid rgba(255, 255, 255, 0.2);
            }
            
            .main-content {
                background: rgba(255, 255, 255, 0.9);
                backdrop-filter: blur(20px);
            }
            
            .chart-container {
                background: rgba(255, 255, 255, 0.9);
                border-radius: 16px;
                padding: 24px;
                box-shadow: 0 8px 32px rgba(0, 0, 0, 0.1);
                border: 1px solid rgba(255, 255, 255, 0.2);
            }
            
            .nav-item {
                padding: 12px 20px;
                border-radius: 12px;
                margin: 4px 0;
                transition: all 0.3s ease;
                cursor: pointer;
            }
            
            .nav-item:hover {
                background: rgba(102, 126, 234, 0.1);
                transform: translateX(4px);
            }
            
            .nav-item.active {
                background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
                color: white;
            }
        </style>
    </head>
    <body>
        {%app_entry%}
        <footer>
            {%config%}
            {%scripts%}
            {%renderer%}
        </footer>
    </body>
</html>
'''

# App layout with professional Next.js style
app.layout = html.Div([
    # Main container with glass morphism
    html.Div([
        # Header with modern design
        html.Div([
            html.Div([
                html.Div([
                    html.I(className="fas fa-satellite-dish", style={'fontSize': '32px', 'color': '#667eea'}),
                    html.Div([
                        html.H1("Multi-fusion Geospatial Analytics", 
                               style={'margin': '0', 'fontSize': '28px', 'fontWeight': '700', 'color': '#1a202c'}),
                        html.P("Advanced Agriculture & Urbanization Analysis Platform", 
                              style={'margin': '0', 'fontSize': '16px', 'color': '#718096', 'fontWeight': '400'})
                    ], style={'marginLeft': '16px'})
                ], style={'display': 'flex', 'alignItems': 'center'}),
                
                # Status indicators
                html.Div([
                    html.Div([
                        html.Span(className="status-indicator status-online"),
                        html.Span("System Online", style={'fontSize': '14px', 'fontWeight': '500'})
                    ], style={'marginRight': '24px'}),
                    html.Div([
                        html.I(className="fas fa-bell", style={'fontSize': '18px', 'color': '#667eea', 'cursor': 'pointer'})
                    ])
                ], style={'display': 'flex', 'alignItems': 'center'})
            ], style={'display': 'flex', 'justifyContent': 'space-between', 'alignItems': 'center', 'padding': '24px 32px'})
        ], style={'background': 'rgba(255, 255, 255, 0.9)', 'backdropFilter': 'blur(20px)', 'borderBottom': '1px solid rgba(255, 255, 255, 0.2)'}),
        
        # Main content area
        html.Div([
            dbc.Row([
                # Left sidebar
                dbc.Col([
                    html.Div([
                        # Navigation
                        html.Div([
                            html.H6("NAVIGATION", style={'color': '#718096', 'fontSize': '12px', 'fontWeight': '600', 'letterSpacing': '1px', 'marginBottom': '16px'}),
                            html.Div([
                                html.Div([
                                    html.I(className="fas fa-tachometer-alt", style={'marginRight': '12px', 'color': '#667eea'}),
                                    html.Span("Dashboard", style={'fontWeight': '500'})
                                ], className="nav-item active"),
                                html.Div([
                                    html.I(className="fas fa-upload", style={'marginRight': '12px', 'color': '#718096'}),
                                    html.Span("Data Upload", style={'fontWeight': '500'})
                                ], className="nav-item"),
                                html.Div([
                                    html.I(className="fas fa-chart-line", style={'marginRight': '12px', 'color': '#718096'}),
                                    html.Span("Analytics", style={'fontWeight': '500'})
                                ], className="nav-item"),
                                html.Div([
                                    html.I(className="fas fa-cogs", style={'marginRight': '12px', 'color': '#718096'}),
                                    html.Span("Settings", style={'fontWeight': '500'})
                                ], className="nav-item")
                            ])
                        ], style={'marginBottom': '32px'}),
                        
                        # Quick stats
                        html.Div([
                            html.H6("QUICK STATS", style={'color': '#718096', 'fontSize': '12px', 'fontWeight': '600', 'letterSpacing': '1px', 'marginBottom': '16px'}),
                            html.Div([
                                html.Div([
                                    html.Div([
                                        html.I(className="fas fa-satellite", style={'fontSize': '24px', 'color': '#667eea'}),
                                        html.Div([
                                            html.H4("3", style={'margin': '0', 'fontSize': '24px', 'fontWeight': '700', 'color': '#1a202c'}),
                                            html.P("Datasets", style={'margin': '0', 'fontSize': '12px', 'color': '#718096'})
                                        ], style={'marginLeft': '12px'})
                                    ], style={'display': 'flex', 'alignItems': 'center', 'padding': '16px', 'background': 'rgba(102, 126, 234, 0.1)', 'borderRadius': '12px', 'marginBottom': '12px'}),
                                    
                                    html.Div([
                                        html.I(className="fas fa-chart-bar", style={'fontSize': '24px', 'color': '#10b981'}),
                                        html.Div([
                                            html.H4("12", style={'margin': '0', 'fontSize': '24px', 'fontWeight': '700', 'color': '#1a202c'}),
                                            html.P("Analyses", style={'margin': '0', 'fontSize': '12px', 'color': '#718096'})
                                        ], style={'marginLeft': '12px'})
                                    ], style={'display': 'flex', 'alignItems': 'center', 'padding': '16px', 'background': 'rgba(16, 185, 129, 0.1)', 'borderRadius': '12px', 'marginBottom': '12px'}),
                                    
                                    html.Div([
                                        html.I(className="fas fa-map-marked-alt", style={'fontSize': '24px', 'color': '#f59e0b'}),
                                        html.Div([
                                            html.H4("5", style={'margin': '0', 'fontSize': '24px', 'fontWeight': '700', 'color': '#1a202c'}),
                                            html.P("Maps", style={'margin': '0', 'fontSize': '12px', 'color': '#718096'})
                                        ], style={'marginLeft': '12px'})
                                    ], style={'display': 'flex', 'alignItems': 'center', 'padding': '16px', 'background': 'rgba(245, 158, 11, 0.1)', 'borderRadius': '12px'})
                                ])
                            ])
                        ])
                    ], className="sidebar", style={'padding': '24px', 'height': '100%'})
                ], width=3),
                
                # Main content area
                dbc.Col([
                    html.Div([
                        # Top metrics row
                        dbc.Row([
                            dbc.Col([
                                html.Div([
                                    html.Div([
                                        html.I(className="fas fa-satellite-dish", style={'fontSize': '32px', 'color': 'white'}),
                                        html.Div([
                                            html.H3("Sentinel-2", style={'margin': '0', 'fontSize': '18px', 'fontWeight': '600'}),
                                            html.P("Multi-band Imagery", style={'margin': '0', 'fontSize': '14px', 'opacity': '0.9'})
                                        ], style={'marginLeft': '16px'})
                                    ], style={'display': 'flex', 'alignItems': 'center', 'marginBottom': '16px'}),
                                    html.Div([
                                        html.H2("6", style={'margin': '0', 'fontSize': '32px', 'fontWeight': '700'}),
                                        html.P("Available Bands", style={'margin': '0', 'fontSize': '14px', 'opacity': '0.9'})
                                    ])
                                ], className="metric-card")
                            ], width=3),
                            dbc.Col([
                                html.Div([
                                    html.Div([
                                        html.I(className="fas fa-microscope", style={'fontSize': '32px', 'color': 'white'}),
                                        html.Div([
                                            html.H3("Hyperspectral", style={'margin': '0', 'fontSize': '18px', 'fontWeight': '600'}),
                                            html.P("High Resolution", style={'margin': '0', 'fontSize': '14px', 'opacity': '0.9'})
                                        ], style={'marginLeft': '16px'})
                                    ], style={'display': 'flex', 'alignItems': 'center', 'marginBottom': '16px'}),
                                    html.Div([
                                        html.H2("50+", style={'margin': '0', 'fontSize': '32px', 'fontWeight': '700'}),
                                        html.P("Spectral Bands", style={'margin': '0', 'fontSize': '14px', 'opacity': '0.9'})
                                    ])
                                ], className="metric-card")
                            ], width=3),
                            dbc.Col([
                                html.Div([
                                    html.Div([
                                        html.I(className="fas fa-drone", style={'fontSize': '32px', 'color': 'white'}),
                                        html.Div([
                                            html.H3("Drone", style={'margin': '0', 'fontSize': '18px', 'fontWeight': '600'}),
                                            html.P("Validation Data", style={'margin': '0', 'fontSize': '14px', 'opacity': '0.9'})
                                        ], style={'marginLeft': '16px'})
                                    ], style={'display': 'flex', 'alignItems': 'center', 'marginBottom': '16px'}),
                                    html.Div([
                                        html.H2("3", style={'margin': '0', 'fontSize': '32px', 'fontWeight': '700'}),
                                        html.P("RGB Channels", style={'margin': '0', 'fontSize': '14px', 'opacity': '0.9'})
                                    ])
                                ], className="metric-card")
                            ], width=3),
                            dbc.Col([
                                html.Div([
                                    html.Div([
                                        html.I(className="fas fa-chart-line", style={'fontSize': '32px', 'color': 'white'}),
                                        html.Div([
                                            html.H3("Analyses", style={'margin': '0', 'fontSize': '18px', 'fontWeight': '600'}),
                                            html.P("Completed", style={'margin': '0', 'fontSize': '14px', 'opacity': '0.9'})
                                        ], style={'marginLeft': '16px'})
                                    ], style={'display': 'flex', 'alignItems': 'center', 'marginBottom': '16px'}),
                                    html.Div([
                                        html.H2("8", style={'margin': '0', 'fontSize': '32px', 'fontWeight': '700'}),
                                        html.P("Vegetation Indices", style={'margin': '0', 'fontSize': '14px', 'opacity': '0.9'})
                                    ])
                                ], className="metric-card")
                            ], width=3)
                        ], className="mb-4"),
                        
                        # Main content grid
                        dbc.Row([
                            # Data upload section
                            dbc.Col([
                                html.Div([
                                    html.H5([
                                        html.I(className="fas fa-cloud-upload-alt", style={'marginRight': '12px', 'color': '#667eea'}),
                                        "Data Upload & Management"
                                    ], style={'marginBottom': '24px', 'fontWeight': '600', 'color': '#1a202c'}),
                                    
                                    # Upload zones
                                    html.Div([
                                        html.Div([
                                            html.Div([
                                                html.I(className="fas fa-satellite", style={'fontSize': '24px', 'color': '#667eea', 'marginBottom': '12px'}),
                                                html.H6("Sentinel-2 Imagery", style={'marginBottom': '8px', 'fontWeight': '600', 'color': '#1a202c'}),
                                                html.P("Multi-band TIFF files", style={'margin': '0', 'fontSize': '14px', 'color': '#718096'})
                                            ], style={'textAlign': 'center', 'marginBottom': '16px'}),
                                            dcc.Upload(
                                                id='upload-sentinel2',
                                                children=html.Div([
                                                    html.I(className="fas fa-cloud-upload-alt", style={'fontSize': '32px', 'color': '#667eea', 'marginBottom': '12px'}),
                                                    html.Br(),
                                                    html.Span("Drop files here or ", style={'color': '#718096'}),
                                                    html.Span("browse", style={'color': '#667eea', 'fontWeight': '600', 'textDecoration': 'underline'})
                                                ]),
                                                style={
                                                    'width': '100%',
                                                    'height': '120px',
                                                    'lineHeight': '120px',
                                                    'textAlign': 'center',
                                                    'border': '2px dashed #e2e8f0',
                                                    'borderRadius': '12px',
                                                    'cursor': 'pointer',
                                                    'transition': 'all 0.3s ease',
                                                    'background': 'rgba(102, 126, 234, 0.05)'
                                                },
                                                multiple=False
                                            ),
                                            html.Div(id='sentinel2-status', className="mt-3")
                                        ], className="upload-zone", style={'padding': '20px', 'marginBottom': '20px'}),
                                        
                                        html.Div([
                                            html.Div([
                                                html.I(className="fas fa-microscope", style={'fontSize': '24px', 'color': '#9b59b6', 'marginBottom': '12px'}),
                                                html.H6("Hyperspectral Imagery", style={'marginBottom': '8px', 'fontWeight': '600', 'color': '#1a202c'}),
                                                html.P("High-spectral resolution TIFF", style={'margin': '0', 'fontSize': '14px', 'color': '#718096'})
                                            ], style={'textAlign': 'center', 'marginBottom': '16px'}),
                                            dcc.Upload(
                                                id='upload-hyperspectral',
                                                children=html.Div([
                                                    html.I(className="fas fa-cloud-upload-alt", style={'fontSize': '32px', 'color': '#9b59b6', 'marginBottom': '12px'}),
                                                    html.Br(),
                                                    html.Span("Drop files here or ", style={'color': '#718096'}),
                                                    html.Span("browse", style={'color': '#9b59b6', 'fontWeight': '600', 'textDecoration': 'underline'})
                                                ]),
                                                style={
                                                    'width': '100%',
                                                    'height': '120px',
                                                    'lineHeight': '120px',
                                                    'textAlign': 'center',
                                                    'border': '2px dashed #e2e8f0',
                                                    'borderRadius': '12px',
                                                    'cursor': 'pointer',
                                                    'transition': 'all 0.3s ease',
                                                    'background': 'rgba(155, 89, 182, 0.05)'
                                                },
                                                multiple=False
                                            ),
                                            html.Div(id='hyperspectral-status', className="mt-3")
                                        ], className="upload-zone", style={'padding': '20px', 'marginBottom': '20px'}),
                                        
                                        html.Div([
                                            html.Div([
                                                html.I(className="fas fa-drone", style={'fontSize': '24px', 'color': '#e74c3c', 'marginBottom': '12px'}),
                                                html.H6("Drone Imagery", style={'marginBottom': '8px', 'fontWeight': '600', 'color': '#1a202c'}),
                                                html.P("Validation & labeling data", style={'margin': '0', 'fontSize': '14px', 'color': '#718096'})
                                            ], style={'textAlign': 'center', 'marginBottom': '16px'}),
                                            dcc.Upload(
                                                id='upload-drone',
                                                children=html.Div([
                                                    html.I(className="fas fa-cloud-upload-alt", style={'fontSize': '32px', 'color': '#e74c3c', 'marginBottom': '12px'}),
                                                    html.Br(),
                                                    html.Span("Drop files here or ", style={'color': '#718096'}),
                                                    html.Span("browse", style={'color': '#e74c3c', 'fontWeight': '600', 'textDecoration': 'underline'})
                                                ]),
                                                style={
                                                    'width': '100%',
                                                    'height': '120px',
                                                    'lineHeight': '120px',
                                                    'textAlign': 'center',
                                                    'border': '2px dashed #e2e8f0',
                                                    'borderRadius': '12px',
                                                    'cursor': 'pointer',
                                                    'transition': 'all 0.3s ease',
                                                    'background': 'rgba(231, 76, 60, 0.05)'
                                                },
                                                multiple=False
                                            ),
                                            html.Div(id='drone-status', className="mt-3")
                                        ], className="upload-zone", style={'padding': '20px'})
                                    ])
                                ], className="glass-card", style={'padding': '24px', 'height': 'fit-content'})
                            ], width=6),
                            
                            # Visualization section
                            dbc.Col([
                                html.Div([
                                    html.H5([
                                        html.I(className="fas fa-chart-area", style={'marginRight': '12px', 'color': '#667eea'}),
                                        "Real-time Analytics"
                                    ], style={'marginBottom': '24px', 'fontWeight': '600', 'color': '#1a202c'}),
                                    
                                    # Map visualization
                                    html.Div([
                                        html.Div([
                                            html.H6("Geospatial Visualization", style={'marginBottom': '16px', 'fontWeight': '600', 'color': '#1a202c'}),
                                            html.Div(id='map-container', style={
                                                'height': '300px',
                                                'background': 'linear-gradient(135deg, #f8f9fa 0%, #e9ecef 100%)',
                                                'borderRadius': '12px',
                                                'display': 'flex',
                                                'alignItems': 'center',
                                                'justifyContent': 'center',
                                                'border': '1px solid #e2e8f0'
                                            })
                                        ], style={'marginBottom': '24px'}),
                                        
                                        # Analysis buttons
                                        html.Div([
                                            html.H6("Agriculture Analysis", style={'marginBottom': '16px', 'fontWeight': '600', 'color': '#1a202c'}),
                                            dbc.Row([
                                                dbc.Col([
                                                    dbc.Button([
                                                        html.I(className="fas fa-leaf", style={'marginRight': '8px'}),
                                                        "NDVI"
                                                    ], id="demo-ndvi-btn", color="success", size="sm", className="w-100 mb-2 btn-modern"),
                                                ], width=6),
                                                dbc.Col([
                                                    dbc.Button([
                                                        html.I(className="fas fa-tint", style={'marginRight': '8px'}),
                                                        "NDWI"
                                                    ], id="demo-ndwi-btn", color="info", size="sm", className="w-100 mb-2 btn-modern"),
                                                ], width=6),
                                                dbc.Col([
                                                    dbc.Button([
                                                        html.I(className="fas fa-tree", style={'marginRight': '8px'}),
                                                        "SAVI"
                                                    ], id="demo-savi-btn", color="warning", size="sm", className="w-100 mb-2 btn-modern"),
                                                ], width=6),
                                                dbc.Col([
                                                    dbc.Button([
                                                        html.I(className="fas fa-chart-line", style={'marginRight': '8px'}),
                                                        "EVI"
                                                    ], id="demo-evi-btn", color="secondary", size="sm", className="w-100 mb-2 btn-modern"),
                                                ], width=6)
                                            ]),
                                            html.Div(id='demo-analysis-results')
                                        ])
                                    ])
                                ], className="glass-card", style={'padding': '24px', 'height': 'fit-content'})
                            ], width=6)
                        ]),
                        
                        # Bottom section - Charts and results
                        dbc.Row([
                            dbc.Col([
                                html.Div([
                                    html.H5([
                                        html.I(className="fas fa-chart-bar", style={'marginRight': '12px', 'color': '#667eea'}),
                                        "Analysis Results"
                                    ], style={'marginBottom': '24px', 'fontWeight': '600', 'color': '#1a202c'}),
                                    dcc.Graph(id='demo-plot', figure={}, style={'height': '300px'})
                                ], className="chart-container")
                            ], width=12)
                        ], className="mt-4")
                    ], className="main-content", style={'padding': '32px'})
                ], width=9)
            ])
        ])
    ], className="main-container")
])

# Callback for agriculture analysis demo
@app.callback(
    Output('demo-analysis-results', 'children'),
    [Input('demo-ndvi-btn', 'n_clicks'),
     Input('demo-ndwi-btn', 'n_clicks'),
     Input('demo-savi-btn', 'n_clicks'),
     Input('demo-evi-btn', 'n_clicks')]
)
def demo_agriculture_analysis(ndvi_clicks, ndwi_clicks, savi_clicks, evi_clicks):
    ctx = callback_context
    if not ctx.triggered:
        return ""
    
    button_id = ctx.triggered[0]['prop_id'].split('.')[0]
    
    try:
        # Generate sample vegetation index data
        np.random.seed(42)
        data = np.random.normal(0.5, 0.2, (50, 50))
        data = np.clip(data, -1, 1)
        
        if button_id == 'demo-ndvi-btn':
            index_name = "NDVI"
            index_formula = "(NIR - Red) / (NIR + Red)"
            color_scale = 'RdYlGn'
            icon = "fas fa-leaf"
            color = "#10b981"
        elif button_id == 'demo-ndwi-btn':
            index_name = "NDWI"
            index_formula = "(Green - NIR) / (Green + NIR)"
            color_scale = 'Blues'
            icon = "fas fa-tint"
            color = "#3b82f6"
        elif button_id == 'demo-savi-btn':
            index_name = "SAVI"
            index_formula = "((NIR - Red) / (NIR + Red + L)) * (1 + L)"
            color_scale = 'RdYlGn'
            icon = "fas fa-tree"
            color = "#f59e0b"
        elif button_id == 'demo-evi-btn':
            index_name = "EVI"
            index_formula = "2.5 * ((NIR - Red) / (NIR + 6*Red - 7.5*Blue + 1))"
            color_scale = 'RdYlGn'
            icon = "fas fa-chart-line"
            color = "#8b5cf6"
        else:
            return ""
        
        # Calculate statistics
        stats = {
            'min': float(np.min(data)),
            'max': float(np.max(data)),
            'mean': float(np.mean(data)),
            'std': float(np.std(data))
        }
        
        # Create visualization
        fig = go.Figure(data=go.Heatmap(
            z=data,
            colorscale=color_scale,
            showscale=True
        ))
        
        fig.update_layout(
            title=f"{index_name} Analysis Results",
            xaxis_title="X Coordinate",
            yaxis_title="Y Coordinate",
            height=200,
            margin=dict(l=0, r=0, t=40, b=0),
            font=dict(size=12),
            plot_bgcolor='rgba(0,0,0,0)',
            paper_bgcolor='rgba(0,0,0,0)'
        )
        
        # Display results
        results = html.Div([
            html.Div([
                html.Div([
                    html.I(className=icon, style={'fontSize': '20px', 'color': color, 'marginRight': '12px'}),
                    html.H6(f"{index_name} Analysis", style={'margin': '0', 'fontWeight': '600', 'color': '#1a202c'})
                ], style={'display': 'flex', 'alignItems': 'center', 'marginBottom': '16px'}),
                html.P([
                    html.Strong("Formula: "),
                    index_formula
                ], style={'marginBottom': '16px', 'fontSize': '14px', 'color': '#718096'}),
                dbc.Row([
                    dbc.Col([
                        html.H6("Statistics", style={'fontSize': '14px', 'fontWeight': '600', 'color': '#1a202c', 'marginBottom': '12px'}),
                        html.Div([
                            html.Div([
                                html.Span("Min: ", style={'fontSize': '12px', 'color': '#718096'}),
                                html.Span(f"{stats['min']:.4f}", style={'fontSize': '12px', 'fontWeight': '600', 'color': '#1a202c'})
                            ], style={'marginBottom': '4px'}),
                            html.Div([
                                html.Span("Max: ", style={'fontSize': '12px', 'color': '#718096'}),
                                html.Span(f"{stats['max']:.4f}", style={'fontSize': '12px', 'fontWeight': '600', 'color': '#1a202c'})
                            ], style={'marginBottom': '4px'}),
                            html.Div([
                                html.Span("Mean: ", style={'fontSize': '12px', 'color': '#718096'}),
                                html.Span(f"{stats['mean']:.4f}", style={'fontSize': '12px', 'fontWeight': '600', 'color': '#1a202c'})
                            ], style={'marginBottom': '4px'}),
                            html.Div([
                                html.Span("Std: ", style={'fontSize': '12px', 'color': '#718096'}),
                                html.Span(f"{stats['std']:.4f}", style={'fontSize': '12px', 'fontWeight': '600', 'color': '#1a202c'})
                            ])
                        ])
                    ], width=6),
                    dbc.Col([
                        dcc.Graph(figure=fig, config={'displayModeBar': False})
                    ], width=6)
                ])
            ], style={'background': 'rgba(255, 255, 255, 0.8)', 'padding': '16px', 'borderRadius': '12px', 'border': '1px solid rgba(255, 255, 255, 0.2)'})
        ], style={'marginTop': '16px'})
        
        return results
        
    except Exception as e:
        return html.Div([
            html.I(className="fas fa-exclamation-triangle", style={'color': '#ef4444', 'marginRight': '8px'}),
            f"Error: {str(e)}"
        ], style={'color': '#ef4444', 'fontSize': '14px', 'marginTop': '16px'})

# Callback for map visualization
@app.callback(
    Output('map-container', 'children'),
    [Input('demo-ndvi-btn', 'n_clicks'),
     Input('demo-ndwi-btn', 'n_clicks'),
     Input('demo-savi-btn', 'n_clicks'),
     Input('demo-evi-btn', 'n_clicks')]
)
def update_map_visualization(ndvi_clicks, ndwi_clicks, savi_clicks, evi_clicks):
    ctx = callback_context
    if not ctx.triggered:
        return html.Div([
            html.I(className="fas fa-map-marked-alt", style={'fontSize': '48px', 'color': '#cbd5e0', 'marginBottom': '16px'}),
            html.H5("Interactive Map", style={'color': '#718096', 'marginBottom': '8px'}),
            html.P("Click any analysis button to see geospatial visualization", 
                  style={'color': '#a0aec0', 'fontSize': '14px'})
        ], style={'textAlign': 'center'})
    
    try:
        # Create a demo map
        fig = go.Figure()
        
        # Add sample bounds (Beijing area)
        fig.add_shape(
            type="rect",
            x0=116.0, y0=39.0,
            x1=116.1, y1=39.1,
            line=dict(color="#667eea", width=3),
            fillcolor="rgba(102, 126, 234, 0.1)"
        )
        
        fig.update_layout(
            title="Geospatial Analysis Area",
            xaxis_title="Longitude",
            yaxis_title="Latitude",
            height=300,
            margin=dict(l=0, r=0, t=40, b=0),
            plot_bgcolor='rgba(0,0,0,0)',
            paper_bgcolor='rgba(0,0,0,0)',
            font=dict(size=12, color='#1a202c')
        )
        
        # Center the map
        fig.update_xaxes(range=[115.9, 116.2])
        fig.update_yaxes(range=[38.9, 39.2])
        
        return dcc.Graph(figure=fig, id='map-plot', config={'displayModeBar': True})
        
    except Exception as e:
        return html.Div([
            html.I(className="fas fa-exclamation-triangle", style={'fontSize': '32px', 'color': '#ef4444', 'marginBottom': '12px'}),
            html.H5("Error", style={'color': '#ef4444', 'marginBottom': '8px'}),
            html.P(f"Error: {str(e)}", style={'color': '#718096', 'fontSize': '14px'})
        ], style={'textAlign': 'center'})

# Callback for demo plot
@app.callback(
    Output('demo-plot', 'figure'),
    [Input('demo-ndvi-btn', 'n_clicks'),
     Input('demo-ndwi-btn', 'n_clicks'),
     Input('demo-savi-btn', 'n_clicks'),
     Input('demo-evi-btn', 'n_clicks')]
)
def update_demo_plot(ndvi_clicks, ndwi_clicks, savi_clicks, evi_clicks):
    ctx = callback_context
    if not ctx.triggered:
        # Default plot
        return go.Figure().add_trace(go.Scatter(
            x=[1, 2, 3, 4, 5, 6, 7, 8],
            y=[0.2, 0.4, 0.6, 0.8, 0.7, 0.9, 0.5, 0.3],
            mode='lines+markers',
            name='Vegetation Index Trend',
            line=dict(color='#667eea', width=3),
            marker=dict(size=8, color='#667eea')
        )).update_layout(
            title="Vegetation Index Time Series",
            xaxis_title="Time (days)",
            yaxis_title="Index Value",
            height=300,
            plot_bgcolor='rgba(0,0,0,0)',
            paper_bgcolor='rgba(0,0,0,0)',
            font=dict(size=12, color='#1a202c'),
            title_font_size=16
        )
    
    # Generate sample trend data
    np.random.seed(42)
    x = np.linspace(0, 10, 50)
    y = 0.5 + 0.3 * np.sin(x) + np.random.normal(0, 0.1, 50)
    
    return go.Figure().add_trace(go.Scatter(
        x=x,
        y=y,
        mode='lines+markers',
        name='Vegetation Index Trend',
        line=dict(color='#667eea', width=3),
        marker=dict(size=6, color='#667eea')
    )).update_layout(
        title="Vegetation Index Time Series",
        xaxis_title="Time (days)",
        yaxis_title="Index Value",
        height=300,
        plot_bgcolor='rgba(0,0,0,0)',
        paper_bgcolor='rgba(0,0,0,0)',
        font=dict(size=12, color='#1a202c'),
        title_font_size=16
    )

if __name__ == '__main__':
    app.run_server(debug=True, host='0.0.0.0', port=8050)
