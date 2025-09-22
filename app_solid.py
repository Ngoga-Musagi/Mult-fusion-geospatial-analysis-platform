"""
Multi-fusion Geospatial Analytics Platform - Functional Version
Clean, professional dashboard with real geospatial capabilities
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

# Import our utility modules
try:
    from utils.raster_utils import RasterProcessor, detect_sentinel2_bands, detect_hyperspectral_bands
    from utils.agriculture_indices import AgricultureIndices, calculate_all_indices
    from utils.map_utils import MapVisualizer, create_map_component
    GEOSPATIAL_AVAILABLE = True
except ImportError as e:
    print(f"Geospatial libraries not available: {e}")
    GEOSPATIAL_AVAILABLE = False

# Set up logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Global variables for storing uploaded data
uploaded_files = {
    'sentinel2': None,
    'hyperspectral': None,
    'drone': None
}

uploaded_data = {
    'sentinel2': {'file_path': None, 'band_mapping': {}, 'raster_info': None},
    'hyperspectral': {'file_path': None, 'band_mapping': {}, 'raster_info': None},
    'drone': {'file_path': None, 'band_mapping': {}, 'raster_info': None}
}

# Initialize processors
if GEOSPATIAL_AVAILABLE:
    raster_processor = RasterProcessor()
    map_visualizer = MapVisualizer()
else:
    raster_processor = None
    map_visualizer = None

# Initialize Dash app with clean theme
app = dash.Dash(__name__, external_stylesheets=[
    dbc.themes.BOOTSTRAP,
    "https://cdnjs.cloudflare.com/ajax/libs/font-awesome/6.4.0/css/all.min.css",
    "https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700&display=swap"
])
app.title = "AgriGeo Analytics Platform"

# Configure Mapbox (using public token for demo - in production use your own token)
import plotly.graph_objects as go
import plotly.express as px
px.set_mapbox_access_token("pk.eyJ1IjoibWFwYm94IiwiYSI6ImNpejY4NXVycTA2emYycXBndHRqcmZ3N3gifQ.rJcFIG214AriISLbB6B5aw")

# Custom CSS for solid colors (no gradients)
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
                background: #f8f9fa;
                margin: 0;
                padding: 0;
                min-height: 100vh;
            }
            
            .main-container {
                background: #ffffff;
                margin: 0;
                box-shadow: none;
                overflow: hidden;
                min-height: 100vh;
            }
            
            .glass-card {
                background: #ffffff;
                border: 1px solid #e9ecef;
                border-radius: 8px;
                box-shadow: 0 2px 4px rgba(0, 0, 0, 0.1);
            }
            
            .upload-zone {
                background: #ffffff;
                border: 2px dashed #dee2e6;
                border-radius: 6px;
                transition: all 0.3s ease;
                cursor: pointer;
            }
            
            .upload-zone:hover {
                border-color: #28a745;
                background: #f8fff8;
            }
            
            .metric-card {
                background: #28a745;
                color: white;
                border-radius: 8px;
                padding: 20px;
                text-align: center;
                box-shadow: 0 2px 8px rgba(40, 167, 69, 0.2);
                transition: transform 0.3s ease;
                border: none;
            }
            
            .metric-card:hover {
                transform: translateY(-2px);
                box-shadow: 0 4px 12px rgba(40, 167, 69, 0.3);
            }
            
            .btn-natural {
                background: #28a745;
                border: none;
                border-radius: 6px;
                padding: 8px 16px;
                font-weight: 500;
                color: white;
                transition: all 0.3s ease;
                box-shadow: 0 2px 4px rgba(40, 167, 69, 0.2);
                font-size: 13px;
            }
            
            .btn-natural:hover {
                background: #218838;
                color: white;
                box-shadow: 0 3px 6px rgba(40, 167, 69, 0.3);
            }
            
            .btn-secondary-natural {
                background: #6c757d;
                border: none;
                border-radius: 6px;
                padding: 8px 16px;
                font-weight: 500;
                color: white;
                transition: all 0.3s ease;
                box-shadow: 0 2px 4px rgba(108, 117, 125, 0.2);
                font-size: 13px;
            }
            
            .btn-secondary-natural:hover {
                background: #5a6268;
                color: white;
                box-shadow: 0 3px 6px rgba(108, 117, 125, 0.3);
            }
            
            .status-indicator {
                width: 8px;
                height: 8px;
                border-radius: 50%;
                display: inline-block;
                margin-right: 6px;
            }
            
            .status-online { background: #28a745; }
            .status-processing { background: #ffc107; }
            .status-offline { background: #dc3545; }
            
            .sidebar {
                background: #ffffff;
                border-right: 1px solid #e9ecef;
            }
            
            .main-content {
                background: #ffffff;
            }
            
            .chart-container {
                background: #ffffff;
                border-radius: 8px;
                padding: 20px;
                box-shadow: 0 2px 4px rgba(0, 0, 0, 0.1);
                border: 1px solid #e9ecef;
            }
            
            .nav-item {
                padding: 10px 14px;
                border-radius: 6px;
                margin: 2px 0;
                transition: all 0.3s ease;
                cursor: pointer;
                font-size: 14px;
            }
            
            .nav-item:hover {
                background: #f8f9fa;
            }
            
            .nav-item.active {
                background: #28a745;
                color: white;
            }
            
            .header-solid {
                background: #343a40;
            }
            
            .section-title {
                color: #495057;
                font-weight: 600;
                font-size: 16px;
                margin-bottom: 16px;
            }
            
            .card-header-natural {
                background: #28a745;
                color: white;
                border-radius: 6px 6px 0 0;
                padding: 14px 18px;
                font-weight: 600;
            }
            
            .upload-icon {
                color: #28a745;
                font-size: 22px;
                margin-bottom: 6px;
            }
            
            .upload-title {
                color: #495057;
                font-weight: 600;
                font-size: 14px;
                margin-bottom: 4px;
            }
            
            .upload-subtitle {
                color: #6c757d;
                font-size: 12px;
                margin-bottom: 10px;
            }
            
            .metric-card-sentinel {
                background: #007bff;
            }
            
            .metric-card-hyperspectral {
                background: #6f42c1;
            }
            
            .metric-card-drone {
                background: #dc3545;
            }
            
            .metric-card-analysis {
                background: #fd7e14;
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

# App layout with solid colors
app.layout = html.Div([
    # Main container
    html.Div([
        # Header with solid dark color
        html.Div([
            html.Div([
                html.Div([
                    html.I(className="fas fa-seedling", style={'fontSize': '24px', 'color': 'white', 'marginRight': '10px'}),
                    html.Div([
                        html.H1("AgriGeo Analytics Platform", 
                               style={'margin': '0', 'fontSize': '22px', 'fontWeight': '600', 'color': 'white'}),
                        html.P("Advanced Agriculture & Environmental Analysis", 
                              style={'margin': '0', 'fontSize': '13px', 'color': '#adb5bd', 'fontWeight': '400'})
                    ])
                ], style={'display': 'flex', 'alignItems': 'center'}),
                
                # Status indicators
                html.Div([
                    html.Div([
                        html.Span(className="status-indicator status-online"),
                        html.Span("System Active", style={'fontSize': '12px', 'fontWeight': '500', 'color': 'white'})
                    ], style={'marginRight': '18px'}),
                    html.Div([
                        html.I(className="fas fa-bell", style={'fontSize': '14px', 'color': '#adb5bd', 'cursor': 'pointer'})
                    ])
                ], style={'display': 'flex', 'alignItems': 'center'})
            ], style={'display': 'flex', 'justifyContent': 'space-between', 'alignItems': 'center', 'padding': '14px 20px'})
        ], className="header-solid"),
        
        # Main content area
        html.Div([
            dbc.Row([
                # Left sidebar
                dbc.Col([
                    html.Div([
                        # Navigation
                        html.Div([
                            html.H6("NAVIGATION", style={'color': '#6c757d', 'fontSize': '10px', 'fontWeight': '600', 'letterSpacing': '0.5px', 'marginBottom': '10px', 'textTransform': 'uppercase'}),
                            html.Div([
                                html.Div([
                                    html.I(className="fas fa-chart-line", style={'marginRight': '8px', 'color': 'white', 'fontSize': '13px'}),
                                    html.Span("Dashboard", style={'fontWeight': '500', 'fontSize': '13px'})
                                ], className="nav-item active"),
                                html.Div([
                                    html.I(className="fas fa-cloud-upload-alt", style={'marginRight': '8px', 'color': '#6c757d', 'fontSize': '13px'}),
                                    html.Span("Data Upload", style={'fontWeight': '500', 'fontSize': '13px'})
                                ], className="nav-item"),
                                html.Div([
                                    html.I(className="fas fa-microscope", style={'marginRight': '8px', 'color': '#6c757d', 'fontSize': '13px'}),
                                    html.Span("Analysis", style={'fontWeight': '500', 'fontSize': '13px'})
                                ], className="nav-item"),
                                html.Div([
                                    html.I(className="fas fa-cog", style={'marginRight': '8px', 'color': '#6c757d', 'fontSize': '13px'}),
                                    html.Span("Settings", style={'fontWeight': '500', 'fontSize': '13px'})
                                ], className="nav-item")
                            ])
                        ], style={'marginBottom': '20px'}),
                        
                        # Quick stats
                        html.Div([
                            html.H6("SYSTEM STATUS", style={'color': '#6c757d', 'fontSize': '10px', 'fontWeight': '600', 'letterSpacing': '0.5px', 'marginBottom': '10px', 'textTransform': 'uppercase'}),
                            html.Div([
                                html.Div([
                                    html.Div([
                                        html.I(className="fas fa-database", style={'fontSize': '18px', 'color': '#28a745'}),
                                        html.Div([
                                            html.H4("3", style={'margin': '0', 'fontSize': '18px', 'fontWeight': '600', 'color': '#495057'}),
                                            html.P("Datasets", style={'margin': '0', 'fontSize': '10px', 'color': '#6c757d'})
                                        ], style={'marginLeft': '8px'})
                                    ], style={'display': 'flex', 'alignItems': 'center', 'padding': '10px', 'background': '#f8f9fa', 'borderRadius': '6px', 'marginBottom': '6px'}),
                                    
                                    html.Div([
                                        html.I(className="fas fa-chart-bar", style={'fontSize': '18px', 'color': '#007bff'}),
                                        html.Div([
                                            html.H4("12", style={'margin': '0', 'fontSize': '18px', 'fontWeight': '600', 'color': '#495057'}),
                                            html.P("Analyses", style={'margin': '0', 'fontSize': '10px', 'color': '#6c757d'})
                                        ], style={'marginLeft': '8px'})
                                    ], style={'display': 'flex', 'alignItems': 'center', 'padding': '10px', 'background': '#f8f9fa', 'borderRadius': '6px', 'marginBottom': '6px'}),
                                    
                                    html.Div([
                                        html.I(className="fas fa-map", style={'fontSize': '18px', 'color': '#6f42c1'}),
                                        html.Div([
                                            html.H4("5", style={'margin': '0', 'fontSize': '18px', 'fontWeight': '600', 'color': '#495057'}),
                                            html.P("Maps", style={'margin': '0', 'fontSize': '10px', 'color': '#6c757d'})
                                        ], style={'marginLeft': '8px'})
                                    ], style={'display': 'flex', 'alignItems': 'center', 'padding': '10px', 'background': '#f8f9fa', 'borderRadius': '6px'})
                                ])
                            ])
                        ])
                    ], className="sidebar", style={'padding': '16px', 'height': '100%'})
                ], width=3),
                
                # Main content area
                dbc.Col([
                    html.Div([
                        # Top metrics row
                        dbc.Row([
                            dbc.Col([
                                html.Div([
                                    html.Div([
                                        html.I(className="fas fa-satellite", style={'fontSize': '20px', 'color': 'white'}),
                                        html.Div([
                                            html.H3("Sentinel-2", style={'margin': '0', 'fontSize': '14px', 'fontWeight': '600'}),
                                            html.P("Multi-band Imagery", style={'margin': '0', 'fontSize': '11px', 'opacity': '0.9'})
                                        ], style={'marginLeft': '10px'})
                                    ], style={'display': 'flex', 'alignItems': 'center', 'marginBottom': '10px'}),
                                    html.Div([
                                        html.H2("6", style={'margin': '0', 'fontSize': '24px', 'fontWeight': '700'}),
                                        html.P("Available Bands", style={'margin': '0', 'fontSize': '11px', 'opacity': '0.9'})
                                    ])
                                ], className="metric-card metric-card-sentinel")
                            ], width=3),
                            dbc.Col([
                                html.Div([
                                    html.Div([
                                        html.I(className="fas fa-microscope", style={'fontSize': '20px', 'color': 'white'}),
                                        html.Div([
                                            html.H3("Hyperspectral", style={'margin': '0', 'fontSize': '14px', 'fontWeight': '600'}),
                                            html.P("High Resolution", style={'margin': '0', 'fontSize': '11px', 'opacity': '0.9'})
                                        ], style={'marginLeft': '10px'})
                                    ], style={'display': 'flex', 'alignItems': 'center', 'marginBottom': '10px'}),
                                    html.Div([
                                        html.H2("50+", style={'margin': '0', 'fontSize': '24px', 'fontWeight': '700'}),
                                        html.P("Spectral Bands", style={'margin': '0', 'fontSize': '11px', 'opacity': '0.9'})
                                    ])
                                ], className="metric-card metric-card-hyperspectral")
                            ], width=3),
                            dbc.Col([
                                html.Div([
                                    html.Div([
                                        html.I(className="fas fa-drone", style={'fontSize': '20px', 'color': 'white'}),
                                        html.Div([
                                            html.H3("Drone", style={'margin': '0', 'fontSize': '14px', 'fontWeight': '600'}),
                                            html.P("Validation Data", style={'margin': '0', 'fontSize': '11px', 'opacity': '0.9'})
                                        ], style={'marginLeft': '10px'})
                                    ], style={'display': 'flex', 'alignItems': 'center', 'marginBottom': '10px'}),
                                    html.Div([
                                        html.H2("3", style={'margin': '0', 'fontSize': '24px', 'fontWeight': '700'}),
                                        html.P("RGB Channels", style={'margin': '0', 'fontSize': '11px', 'opacity': '0.9'})
                                    ])
                                ], className="metric-card metric-card-drone")
                            ], width=3),
                            dbc.Col([
                                html.Div([
                                    html.Div([
                                        html.I(className="fas fa-chart-line", style={'fontSize': '20px', 'color': 'white'}),
                                        html.Div([
                                            html.H3("Analyses", style={'margin': '0', 'fontSize': '14px', 'fontWeight': '600'}),
                                            html.P("Completed", style={'margin': '0', 'fontSize': '11px', 'opacity': '0.9'})
                                        ], style={'marginLeft': '10px'})
                                    ], style={'display': 'flex', 'alignItems': 'center', 'marginBottom': '10px'}),
                                    html.Div([
                                        html.H2("8", style={'margin': '0', 'fontSize': '24px', 'fontWeight': '700'}),
                                        html.P("Vegetation Indices", style={'margin': '0', 'fontSize': '11px', 'opacity': '0.9'})
                                    ])
                                ], className="metric-card metric-card-analysis")
                            ], width=3)
                        ], className="mb-3"),
                        
                        # Main content grid
                        dbc.Row([
                            # Data upload section
                            dbc.Col([
                                html.Div([
                                    html.H5([
                                        html.I(className="fas fa-cloud-upload-alt", style={'marginRight': '8px', 'color': '#495057'}),
                                        "Data Upload & Management"
                                    ], className="section-title"),
                                    
                                    # Upload zones
                                    html.Div([
                                        html.Div([
                                            html.Div([
                                                html.I(className="fas fa-satellite upload-icon"),
                                                html.H6("Sentinel-2 Imagery", className="upload-title"),
                                                html.P("Multi-band TIFF files", className="upload-subtitle")
                                            ], style={'textAlign': 'center', 'marginBottom': '10px'}),
                                            dcc.Upload(
                                                id='upload-sentinel2',
                                                children=html.Div([
                                                    html.I(className="fas fa-cloud-upload-alt", style={'fontSize': '24px', 'color': '#007bff', 'marginBottom': '6px'}),
                                                    html.Br(),
                                                    html.Span("Drop files here or ", style={'color': '#6c757d', 'fontSize': '12px'}),
                                                    html.Span("browse", style={'color': '#007bff', 'fontWeight': '600', 'textDecoration': 'underline', 'fontSize': '12px'})
                                                ]),
                                                style={
                                                    'width': '100%',
                                                    'height': '90px',
                                                    'lineHeight': '90px',
                                                    'textAlign': 'center',
                                                    'border': '2px dashed #dee2e6',
                                                    'borderRadius': '6px',
                                                    'cursor': 'pointer',
                                                    'transition': 'all 0.3s ease',
                                                    'background': '#ffffff'
                                                },
                                                multiple=False
                                            ),
                                            html.Div(id='sentinel2-status', className="mt-2")
                                        ], className="upload-zone", style={'padding': '14px', 'marginBottom': '14px'}),
                                        
                                        html.Div([
                                            html.Div([
                                                html.I(className="fas fa-microscope upload-icon"),
                                                html.H6("Hyperspectral Imagery", className="upload-title"),
                                                html.P("High-spectral resolution TIFF", className="upload-subtitle")
                                            ], style={'textAlign': 'center', 'marginBottom': '10px'}),
                                            dcc.Upload(
                                                id='upload-hyperspectral',
                                                children=html.Div([
                                                    html.I(className="fas fa-cloud-upload-alt", style={'fontSize': '24px', 'color': '#6f42c1', 'marginBottom': '6px'}),
                                                    html.Br(),
                                                    html.Span("Drop files here or ", style={'color': '#6c757d', 'fontSize': '12px'}),
                                                    html.Span("browse", style={'color': '#6f42c1', 'fontWeight': '600', 'textDecoration': 'underline', 'fontSize': '12px'})
                                                ]),
                                                style={
                                                    'width': '100%',
                                                    'height': '90px',
                                                    'lineHeight': '90px',
                                                    'textAlign': 'center',
                                                    'border': '2px dashed #dee2e6',
                                                    'borderRadius': '6px',
                                                    'cursor': 'pointer',
                                                    'transition': 'all 0.3s ease',
                                                    'background': '#ffffff'
                                                },
                                                multiple=False
                                            ),
                                            html.Div(id='hyperspectral-status', className="mt-2")
                                        ], className="upload-zone", style={'padding': '14px', 'marginBottom': '14px'}),
                                        
                                        html.Div([
                                            html.Div([
                                                html.I(className="fas fa-drone upload-icon"),
                                                html.H6("Drone Imagery", className="upload-title"),
                                                html.P("Validation & labeling data", className="upload-subtitle")
                                            ], style={'textAlign': 'center', 'marginBottom': '10px'}),
                                            dcc.Upload(
                                                id='upload-drone',
                                                children=html.Div([
                                                    html.I(className="fas fa-cloud-upload-alt", style={'fontSize': '24px', 'color': '#dc3545', 'marginBottom': '6px'}),
                                                    html.Br(),
                                                    html.Span("Drop files here or ", style={'color': '#6c757d', 'fontSize': '12px'}),
                                                    html.Span("browse", style={'color': '#dc3545', 'fontWeight': '600', 'textDecoration': 'underline', 'fontSize': '12px'})
                                                ]),
                                                style={
                                                    'width': '100%',
                                                    'height': '90px',
                                                    'lineHeight': '90px',
                                                    'textAlign': 'center',
                                                    'border': '2px dashed #dee2e6',
                                                    'borderRadius': '6px',
                                                    'cursor': 'pointer',
                                                    'transition': 'all 0.3s ease',
                                                    'background': '#ffffff'
                                                },
                                                multiple=False
                                            ),
                                            html.Div(id='drone-status', className="mt-2")
                                        ], className="upload-zone", style={'padding': '14px'})
                                    ]),
                                    
                                    # Band Selection Section
                                    html.Div([
                                        html.Div([
                                            html.I(className="fas fa-layer-group upload-icon"),
                                            html.H6("Band Selection", className="upload-title"),
                                            html.P("Choose bands to visualize", className="upload-subtitle")
                                        ], style={'textAlign': 'center', 'marginBottom': '10px'}),
                                        
                                        # View Mode Selection
                                        html.Label("View Mode:", style={'fontSize': '12px', 'fontWeight': '600', 'color': '#495057', 'marginBottom': '6px'}),
                                        dcc.RadioItems(
                                            id='view-mode-radio',
                                            options=[
                                                {'label': 'RGB Composite', 'value': 'rgb'},
                                                {'label': 'Single Band', 'value': 'single'},
                                                {'label': 'All Bands', 'value': 'all'}
                                            ],
                                            value='rgb',
                                            style={'fontSize': '11px', 'marginBottom': '10px'}
                                        ),
                                        
                                        # Single Band Selection (shown when single band mode is selected)
                                        html.Div([
                                            html.Label("Select Band:", style={'fontSize': '12px', 'fontWeight': '600', 'color': '#495057', 'marginBottom': '6px'}),
                                            dcc.Dropdown(
                                                id='single-band-dropdown',
                                                placeholder="Select a band...",
                                                style={'fontSize': '11px', 'marginBottom': '10px'}
                                            )
                                        ], id='single-band-container', style={'display': 'none'}),
                                        
                                        # Active Dataset Selection
                                        html.Label("Active Dataset:", style={'fontSize': '12px', 'fontWeight': '600', 'color': '#495057', 'marginBottom': '6px'}),
                                        dcc.Dropdown(
                                            id='active-dataset-dropdown',
                                            options=[
                                                {'label': 'Sentinel-2', 'value': 'sentinel2'},
                                                {'label': 'Hyperspectral', 'value': 'hyperspectral'},
                                                {'label': 'Drone', 'value': 'drone'}
                                            ],
                                            value='sentinel2',
                                            style={'fontSize': '11px', 'marginBottom': '10px'}
                                        )
                                    ], className="upload-zone", style={'padding': '14px', 'marginTop': '14px'})
                                ], className="glass-card", style={'padding': '18px', 'height': 'fit-content'})
                            ], width=6),
                            
                            # Visualization section
                            dbc.Col([
                                html.Div([
                                    html.H5([
                                        html.I(className="fas fa-chart-area", style={'marginRight': '8px', 'color': '#495057'}),
                                        "Real-time Analytics"
                                    ], className="section-title"),
                                    
                                        # Map visualization
                                        html.Div([
                                            html.Div([
                                                html.Div([
                                                    html.H6("Interactive Map", style={'marginBottom': '10px', 'fontWeight': '600', 'color': '#495057', 'fontSize': '13px'}),
                                                    dbc.Button([
                                                        html.I(className="fas fa-expand", style={'marginRight': '4px', 'fontSize': '10px'}),
                                                        "Full View"
                                                    ], id="expand-map-btn", size="sm", className="btn-secondary-natural", style={'float': 'right', 'fontSize': '10px', 'padding': '4px 8px'})
                                                ], style={'display': 'flex', 'justifyContent': 'space-between', 'alignItems': 'center', 'marginBottom': '10px'}),
                                                html.Div(id='map-container', style={
                                                    'height': '220px',
                                                    'background': '#f8f9fa',
                                                    'borderRadius': '6px',
                                                    'display': 'flex',
                                                    'alignItems': 'center',
                                                    'justifyContent': 'center',
                                                    'border': '1px solid #dee2e6',
                                                    'overflow': 'hidden',
                                                    'position': 'relative'
                                                })
                                            ], style={'marginBottom': '16px'}),
                                        
                                        # Analysis buttons
                                        html.Div([
                                            html.H6("Agriculture Analysis", style={'marginBottom': '10px', 'fontWeight': '600', 'color': '#495057', 'fontSize': '13px'}),
                                            dbc.Row([
                                                dbc.Col([
                                                    dbc.Button([
                                                        html.I(className="fas fa-leaf", style={'marginRight': '4px', 'fontSize': '11px'}),
                                                        "NDVI"
                                                    ], id="demo-ndvi-btn", className="w-100 mb-2 btn-natural"),
                                                ], width=6),
                                                dbc.Col([
                                                    dbc.Button([
                                                        html.I(className="fas fa-tint", style={'marginRight': '4px', 'fontSize': '11px'}),
                                                        "NDWI"
                                                    ], id="demo-ndwi-btn", className="w-100 mb-2 btn-secondary-natural"),
                                                ], width=6),
                                                dbc.Col([
                                                    dbc.Button([
                                                        html.I(className="fas fa-tree", style={'marginRight': '4px', 'fontSize': '11px'}),
                                                        "SAVI"
                                                    ], id="demo-savi-btn", className="w-100 mb-2 btn-natural"),
                                                ], width=6),
                                                dbc.Col([
                                                    dbc.Button([
                                                        html.I(className="fas fa-chart-line", style={'marginRight': '4px', 'fontSize': '11px'}),
                                                        "EVI"
                                                    ], id="demo-evi-btn", className="w-100 mb-2 btn-secondary-natural"),
                                                ], width=6)
                                            ]),
                                            html.Div(id='demo-analysis-results')
                                        ])
                                    ])
                                ], className="glass-card", style={'padding': '18px', 'height': 'fit-content'})
                            ], width=6)
                        ]),
                        
                        # Bottom section - Charts and results
                        dbc.Row([
                            dbc.Col([
                                html.Div([
                                    html.H5([
                                        html.I(className="fas fa-chart-bar", style={'marginRight': '8px', 'color': '#495057'}),
                                        "Analysis Results"
                                    ], className="section-title"),
                                    dcc.Graph(id='demo-plot', figure={}, style={'height': '260px'})
                                ], className="chart-container")
                            ], width=12)
                        ], className="mt-3"),
                        
                        # Full-screen map modal
                        dbc.Modal([
                            dbc.ModalHeader([
                                html.Div([
                                    html.H4("Interactive Map - Full View", style={'margin': '0', 'color': 'white'}),
                                    dbc.Button([
                                        html.I(className="fas fa-times")
                                    ], id="close-map-modal", className="btn-close", style={'float': 'right', 'background': 'none', 'border': 'none', 'color': 'white'})
                                ], style={'display': 'flex', 'justifyContent': 'space-between', 'alignItems': 'center', 'width': '100%'})
                            ]),
                            dbc.ModalBody([
                                html.Div(id='full-map-container', style={'height': '70vh', 'width': '100%'})
                            ])
                        ], id="map-modal", is_open=False, size="xl", style={'zIndex': 1050})
                    ], className="main-content", style={'padding': '20px'})
                ], width=9)
            ])
        ])
    ], className="main-container")
])

# Callback for Sentinel-2 file upload
@app.callback(
    Output('sentinel2-status', 'children'),
    [Input('upload-sentinel2', 'contents')],
    [State('upload-sentinel2', 'filename')]
)
def handle_sentinel2_upload(contents, filename):
    if contents is None:
        return ""
    
    try:
        # Decode the uploaded file
        content_type, content_string = contents.split(',')
        decoded = base64.b64decode(content_string)
        
        # Save to temporary file
        temp_path = os.path.join(tempfile.gettempdir(), filename)
        with open(temp_path, 'wb') as f:
            f.write(decoded)
        
        if GEOSPATIAL_AVAILABLE and raster_processor:
            # Process the raster file
            raster_info = raster_processor.read_raster_info(temp_path)
            # Get the actual band count from raster info first
            band_count = raster_info['count']
            
            # Use proper Sentinel-2 band mapping based on actual count
            if band_count >= 12:
                band_mapping = {
                    'Coastal': 1, 'Blue': 2, 'Green': 3, 'Red': 4,
                    'Red Edge 1': 5, 'Red Edge 2': 6, 'Red Edge 3': 7, 'NIR': 8,
                    'Red Edge 4': 9, 'Water Vapor': 10, 'SWIR 1': 11, 'SWIR 2': 12
                }
            elif band_count >= 4:
                band_mapping = {'Blue': 1, 'Green': 2, 'Red': 3, 'NIR': 4}
            else:
                band_mapping = {f'Band_{i}': i for i in range(1, band_count + 1)}
            
            # Store the data
            uploaded_data['sentinel2'] = {
                'file_path': temp_path,
                'band_mapping': band_mapping,
                'raster_info': raster_info
            }
            
            
            return html.Div([
                html.I(className="fas fa-check-circle", style={'color': '#28a745', 'marginRight': '6px'}),
                html.Span(f"Uploaded: {filename}", style={'color': '#28a745', 'fontSize': '12px', 'fontWeight': '500'}),
                html.Br(),
                html.Span(f"Bands: {len(band_mapping)}", style={'color': '#6c757d', 'fontSize': '11px'})
            ])
        else:
            return html.Div([
                html.I(className="fas fa-exclamation-triangle", style={'color': '#ffc107', 'marginRight': '6px'}),
                html.Span("Geospatial libraries not available", style={'color': '#ffc107', 'fontSize': '12px'})
            ])
            
    except Exception as e:
        return html.Div([
            html.I(className="fas fa-times-circle", style={'color': '#dc3545', 'marginRight': '6px'}),
            html.Span(f"Error: {str(e)}", style={'color': '#dc3545', 'fontSize': '12px'})
        ])

# Callback for Hyperspectral file upload
@app.callback(
    Output('hyperspectral-status', 'children'),
    [Input('upload-hyperspectral', 'contents')],
    [State('upload-hyperspectral', 'filename')]
)
def handle_hyperspectral_upload(contents, filename):
    if contents is None:
        return ""
    
    try:
        # Decode the uploaded file
        content_type, content_string = contents.split(',')
        decoded = base64.b64decode(content_string)
        
        # Save to temporary file
        temp_path = os.path.join(tempfile.gettempdir(), filename)
        with open(temp_path, 'wb') as f:
            f.write(decoded)
        
        if GEOSPATIAL_AVAILABLE and raster_processor:
            # Process the raster file
            raster_info = raster_processor.read_raster_info(temp_path)
            band_mapping = detect_hyperspectral_bands(temp_path)
            
            # Store the data
            uploaded_data['hyperspectral'] = {
                'file_path': temp_path,
                'band_mapping': band_mapping,
                'raster_info': raster_info
            }
            
            return html.Div([
                html.I(className="fas fa-check-circle", style={'color': '#28a745', 'marginRight': '6px'}),
                html.Span(f"Uploaded: {filename}", style={'color': '#28a745', 'fontSize': '12px', 'fontWeight': '500'}),
                html.Br(),
                html.Span(f"Bands: {len(band_mapping)}", style={'color': '#6c757d', 'fontSize': '11px'})
            ])
        else:
            return html.Div([
                html.I(className="fas fa-exclamation-triangle", style={'color': '#ffc107', 'marginRight': '6px'}),
                html.Span("Geospatial libraries not available", style={'color': '#ffc107', 'fontSize': '12px'})
            ])
            
    except Exception as e:
        return html.Div([
            html.I(className="fas fa-times-circle", style={'color': '#dc3545', 'marginRight': '6px'}),
            html.Span(f"Error: {str(e)}", style={'color': '#dc3545', 'fontSize': '12px'})
        ])

# Callback for Drone file upload
@app.callback(
    Output('drone-status', 'children'),
    [Input('upload-drone', 'contents')],
    [State('upload-drone', 'filename')]
)
def handle_drone_upload(contents, filename):
    if contents is None:
        return ""
    
    try:
        # Decode the uploaded file
        content_type, content_string = contents.split(',')
        decoded = base64.b64decode(content_string)
        
        # Save to temporary file
        temp_path = os.path.join(tempfile.gettempdir(), filename)
        with open(temp_path, 'wb') as f:
            f.write(decoded)
        
        if GEOSPATIAL_AVAILABLE and raster_processor:
            # Process the raster file
            raster_info = raster_processor.read_raster_info(temp_path)
            band_mapping = {'Red': 1, 'Green': 2, 'Blue': 3} if raster_info['count'] >= 3 else {}
            
            # Store the data
            uploaded_data['drone'] = {
                'file_path': temp_path,
                'band_mapping': band_mapping,
                'raster_info': raster_info
            }
            
            return html.Div([
                html.I(className="fas fa-check-circle", style={'color': '#28a745', 'marginRight': '6px'}),
                html.Span(f"Uploaded: {filename}", style={'color': '#28a745', 'fontSize': '12px', 'fontWeight': '500'}),
                html.Br(),
                html.Span(f"Bands: {len(band_mapping)}", style={'color': '#6c757d', 'fontSize': '11px'})
            ])
        else:
            return html.Div([
                html.I(className="fas fa-exclamation-triangle", style={'color': '#ffc107', 'marginRight': '6px'}),
                html.Span("Geospatial libraries not available", style={'color': '#ffc107', 'fontSize': '12px'})
            ])
            
    except Exception as e:
        return html.Div([
            html.I(className="fas fa-times-circle", style={'color': '#dc3545', 'marginRight': '6px'}),
            html.Span(f"Error: {str(e)}", style={'color': '#dc3545', 'fontSize': '12px'})
        ])

# Callback for agriculture analysis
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
        # Check if we have uploaded data
        active_dataset = None
        if uploaded_data['sentinel2']['file_path']:
            active_dataset = 'sentinel2'
        elif uploaded_data['hyperspectral']['file_path']:
            active_dataset = 'hyperspectral'
        elif uploaded_data['drone']['file_path']:
            active_dataset = 'drone'
        
        if not active_dataset or not GEOSPATIAL_AVAILABLE:
            # Fallback to demo data
            np.random.seed(42)
            data = np.random.normal(0.5, 0.2, (50, 50))
            data = np.clip(data, -1, 1)
        else:
            # Use real data
            file_path = uploaded_data[active_dataset]['file_path']
            band_mapping = uploaded_data[active_dataset]['band_mapping']
            
            # Calculate real vegetation index
            if button_id == 'demo-ndvi-btn' and 'NIR' in band_mapping and 'Red' in band_mapping:
                data = AgricultureIndices.calculate_ndvi(
                    raster_processor.read_bands(file_path, [band_mapping['NIR']])[0][0],
                    raster_processor.read_bands(file_path, [band_mapping['Red']])[0][0],
                    uploaded_data[active_dataset]['raster_info']['nodata']
                )
            elif button_id == 'demo-ndwi-btn' and 'Green' in band_mapping and 'NIR' in band_mapping:
                data = AgricultureIndices.calculate_ndwi(
                    raster_processor.read_bands(file_path, [band_mapping['Green']])[0][0],
                    raster_processor.read_bands(file_path, [band_mapping['NIR']])[0][0],
                    uploaded_data[active_dataset]['raster_info']['nodata']
                )
            elif button_id == 'demo-savi-btn' and 'NIR' in band_mapping and 'Red' in band_mapping:
                data = AgricultureIndices.calculate_savi(
                    raster_processor.read_bands(file_path, [band_mapping['NIR']])[0][0],
                    raster_processor.read_bands(file_path, [band_mapping['Red']])[0][0],
                    nodata=uploaded_data[active_dataset]['raster_info']['nodata']
                )
            elif button_id == 'demo-evi-btn' and 'NIR' in band_mapping and 'Red' in band_mapping and 'Blue' in band_mapping:
                data = AgricultureIndices.calculate_evi(
                    raster_processor.read_bands(file_path, [band_mapping['NIR']])[0][0],
                    raster_processor.read_bands(file_path, [band_mapping['Red']])[0][0],
                    raster_processor.read_bands(file_path, [band_mapping['Blue']])[0][0],
                    uploaded_data[active_dataset]['raster_info']['nodata']
                )
            else:
                # Fallback to demo data if required bands not available
                np.random.seed(42)
                data = np.random.normal(0.5, 0.2, (50, 50))
                data = np.clip(data, -1, 1)
        
        if button_id == 'demo-ndvi-btn':
            index_name = "NDVI"
            index_formula = "(NIR - Red) / (NIR + Red)"
            color_scale = 'RdYlGn'
            icon = "fas fa-leaf"
            color = "#28a745"
        elif button_id == 'demo-ndwi-btn':
            index_name = "NDWI"
            index_formula = "(Green - NIR) / (Green + NIR)"
            color_scale = 'Blues'
            icon = "fas fa-tint"
            color = "#007bff"
        elif button_id == 'demo-savi-btn':
            index_name = "SAVI"
            index_formula = "((NIR - Red) / (NIR + Red + L)) * (1 + L)"
            color_scale = 'RdYlGn'
            icon = "fas fa-tree"
            color = "#28a745"
        elif button_id == 'demo-evi-btn':
            index_name = "EVI"
            index_formula = "2.5 * ((NIR - Red) / (NIR + 6*Red - 7.5*Blue + 1))"
            color_scale = 'RdYlGn'
            icon = "fas fa-chart-line"
            color = "#6c757d"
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
            height=160,
            margin=dict(l=0, r=0, t=25, b=0),
            font=dict(size=10, color='#495057'),
            plot_bgcolor='rgba(0,0,0,0)',
            paper_bgcolor='rgba(0,0,0,0)'
        )
        
        # Display results
        results = html.Div([
            html.Div([
                html.Div([
                    html.I(className=icon, style={'fontSize': '14px', 'color': color, 'marginRight': '6px'}),
                    html.H6(f"{index_name} Analysis", style={'margin': '0', 'fontWeight': '600', 'color': '#495057', 'fontSize': '13px'})
                ], style={'display': 'flex', 'alignItems': 'center', 'marginBottom': '10px'}),
                html.P([
                    html.Strong("Formula: ", style={'color': '#495057'}),
                    index_formula
                ], style={'marginBottom': '10px', 'fontSize': '11px', 'color': '#6c757d'}),
                dbc.Row([
                    dbc.Col([
                        html.H6("Statistics", style={'fontSize': '11px', 'fontWeight': '600', 'color': '#495057', 'marginBottom': '6px'}),
                        html.Div([
                            html.Div([
                                html.Span("Min: ", style={'fontSize': '10px', 'color': '#6c757d'}),
                                html.Span(f"{stats['min']:.4f}", style={'fontSize': '10px', 'fontWeight': '600', 'color': '#495057'})
                            ], style={'marginBottom': '2px'}),
                            html.Div([
                                html.Span("Max: ", style={'fontSize': '10px', 'color': '#6c757d'}),
                                html.Span(f"{stats['max']:.4f}", style={'fontSize': '10px', 'fontWeight': '600', 'color': '#495057'})
                            ], style={'marginBottom': '2px'}),
                            html.Div([
                                html.Span("Mean: ", style={'fontSize': '10px', 'color': '#6c757d'}),
                                html.Span(f"{stats['mean']:.4f}", style={'fontSize': '10px', 'fontWeight': '600', 'color': '#495057'})
                            ], style={'marginBottom': '2px'}),
                            html.Div([
                                html.Span("Std: ", style={'fontSize': '10px', 'color': '#6c757d'}),
                                html.Span(f"{stats['std']:.4f}", style={'fontSize': '10px', 'fontWeight': '600', 'color': '#495057'})
                            ])
                        ])
                    ], width=6),
                    dbc.Col([
                        dcc.Graph(figure=fig, config={'displayModeBar': False})
                    ], width=6)
                ])
            ], style={'background': '#f8f9fa', 'padding': '10px', 'borderRadius': '6px', 'border': '1px solid #e9ecef'})
        ], style={'marginTop': '10px'})
        
        return results
        
    except Exception as e:
        return html.Div([
            html.I(className="fas fa-exclamation-triangle", style={'color': '#dc3545', 'marginRight': '4px', 'fontSize': '11px'}),
            f"Error: {str(e)}"
        ], style={'color': '#dc3545', 'fontSize': '11px', 'marginTop': '10px'})

# Callback for map visualization
@app.callback(
    Output('map-container', 'children'),
    [Input('upload-sentinel2', 'contents'),
     Input('upload-hyperspectral', 'contents'),
     Input('upload-drone', 'contents'),
     Input('view-mode-radio', 'value'),
     Input('single-band-dropdown', 'value'),
     Input('active-dataset-dropdown', 'value')]
)
def update_map_visualization(sentinel2_contents, hyperspectral_contents, drone_contents, view_mode, selected_band, active_dataset_override):
    try:
        # Set default values for new parameters
        if view_mode is None:
            view_mode = 'rgb'
        if selected_band is None:
            selected_band = None
        if active_dataset_override is None:
            active_dataset_override = None
            
        # Check if we have any uploaded data
        active_dataset = active_dataset_override
        if not active_dataset:
            if uploaded_data.get('sentinel2', {}).get('file_path'):
                active_dataset = 'sentinel2'
            elif uploaded_data.get('hyperspectral', {}).get('file_path'):
                active_dataset = 'hyperspectral'
            elif uploaded_data.get('drone', {}).get('file_path'):
                active_dataset = 'drone'
        
        if not active_dataset:
            return html.Div([
                html.I(className="fas fa-map-marked-alt", style={'fontSize': '32px', 'color': '#dee2e6', 'marginBottom': '10px'}),
                html.H5("Interactive Map", style={'color': '#6c757d', 'marginBottom': '4px', 'fontSize': '14px'}),
                html.P("Upload a TIFF file to see geospatial visualization", 
                      style={'color': '#adb5bd', 'fontSize': '11px'})
            ], style={'textAlign': 'center'})
        
        # Check if the active dataset has the required data
        if active_dataset not in uploaded_data or not uploaded_data[active_dataset].get('file_path'):
            return html.Div([
                html.I(className="fas fa-map-marked-alt", style={'fontSize': '32px', 'color': '#dee2e6', 'marginBottom': '10px'}),
                html.H5("Interactive Map", style={'color': '#6c757d', 'marginBottom': '4px', 'fontSize': '14px'}),
                html.P("Upload a TIFF file to see geospatial visualization", 
                      style={'color': '#adb5bd', 'fontSize': '11px'})
            ], style={'textAlign': 'center'})
        
        if not GEOSPATIAL_AVAILABLE:
            return html.Div([
                html.I(className="fas fa-exclamation-triangle", style={'fontSize': '32px', 'color': '#ffc107', 'marginBottom': '10px'}),
                html.H5("Geospatial Libraries Required", style={'color': '#6c757d', 'marginBottom': '4px', 'fontSize': '14px'}),
                html.P("Please install rasterio and GDAL to view geospatial data", 
                      style={'color': '#adb5bd', 'fontSize': '11px'})
            ], style={'textAlign': 'center'})
        
        # Get raster bounds and data with error checking
        try:
            raster_info = uploaded_data[active_dataset].get('raster_info')
            if not raster_info:
                return html.Div([
                    html.I(className="fas fa-exclamation-triangle", style={'fontSize': '32px', 'color': '#ffc107', 'marginBottom': '10px'}),
                    html.H5("Data Processing Error", style={'color': '#6c757d', 'marginBottom': '4px', 'fontSize': '14px'}),
                    html.P("Raster information not available. Please re-upload the file.", 
                          style={'color': '#adb5bd', 'fontSize': '11px'})
                ], style={'textAlign': 'center'})
            
            bounds = raster_info.get('bounds')
            file_path = uploaded_data[active_dataset].get('file_path')
            band_mapping = uploaded_data[active_dataset].get('band_mapping', {})
            
            if not bounds or not file_path:
                return html.Div([
                    html.I(className="fas fa-exclamation-triangle", style={'fontSize': '32px', 'color': '#ffc107', 'marginBottom': '10px'}),
                    html.H5("Data Processing Error", style={'color': '#6c757d', 'marginBottom': '4px', 'fontSize': '14px'}),
                    html.P("Required data not available. Please re-upload the file.", 
                          style={'color': '#adb5bd', 'fontSize': '11px'})
                ], style={'textAlign': 'center'})
                
        except (KeyError, TypeError) as e:
            return html.Div([
                html.I(className="fas fa-exclamation-triangle", style={'fontSize': '32px', 'color': '#ffc107', 'marginBottom': '10px'}),
                html.H5("Data Access Error", style={'color': '#6c757d', 'marginBottom': '4px', 'fontSize': '14px'}),
                html.P("Error accessing uploaded data. Please re-upload the file.", 
                      style={'color': '#adb5bd', 'fontSize': '11px'})
            ], style={'textAlign': 'center'})
        
        # Create RGB composite or single band visualization
        fig = go.Figure()
        
        try:
            # Create a proper interactive map using Mapbox
            # Convert UTM coordinates to lat/lon for proper map display
            from rasterio.warp import transform
            
            # Get the CRS and bounds
            crs = raster_info['crs']
            bounds = raster_info['bounds']
            
            # Convert bounds to lat/lon if needed
            if crs and str(crs) != 'EPSG:4326':
                # Convert from UTM to WGS84 (lat/lon) - fix the transform call
                left_lon, bottom_lat = transform(crs, 'EPSG:4326', [bounds.left], [bounds.bottom])
                right_lon, top_lat = transform(crs, 'EPSG:4326', [bounds.right], [bounds.top])
                bounds_latlon = {
                    'left': left_lon[0], 'right': right_lon[0], 
                    'bottom': bottom_lat[0], 'top': top_lat[0]
                }
            else:
                bounds_latlon = {
                    'left': bounds.left, 'right': bounds.right,
                    'bottom': bounds.bottom, 'top': bounds.top
                }
            
            # Create RGB composite for overlay
            if 'Red' in band_mapping and 'Green' in band_mapping and 'Blue' in band_mapping:
                # Create RGB composite
                rgb_data = raster_processor.read_bands(file_path, [
                    band_mapping['Red'], 
                    band_mapping['Green'], 
                    band_mapping['Blue']
                ])[0]
                
                # Resample for better performance (limit to 500x500)
                if rgb_data.shape[1] > 500 or rgb_data.shape[2] > 500:
                    scale_factor = min(500 / rgb_data.shape[1], 500 / rgb_data.shape[2])
                    new_height = int(rgb_data.shape[1] * scale_factor)
                    new_width = int(rgb_data.shape[2] * scale_factor)
                    
                    # Simple resampling using numpy
                    rgb_resampled = np.zeros((3, new_height, new_width))
                    for i in range(3):
                        y_indices = np.linspace(0, rgb_data.shape[1]-1, new_height).astype(int)
                        x_indices = np.linspace(0, rgb_data.shape[2]-1, new_width).astype(int)
                        rgb_resampled[i] = rgb_data[i][np.ix_(y_indices, x_indices)]
                    rgb_data = rgb_resampled
                
                # Normalize to 0-255 range for proper RGB display
                rgb_normalized = np.zeros((rgb_data.shape[1], rgb_data.shape[2], 3), dtype=np.uint8)
                for i in range(3):
                    band_data = rgb_data[i]
                    if raster_info['nodata'] is not None:
                        band_data = np.where(band_data == raster_info['nodata'], np.nan, band_data)
                    
                    min_val = np.nanmin(band_data)
                    max_val = np.nanmax(band_data)
                    
                    if max_val > min_val:
                        normalized = ((band_data - min_val) / (max_val - min_val) * 255).astype(np.uint8)
                        rgb_normalized[:, :, i] = normalized
                
                # Create coordinate arrays for the resampled data
                height, width = rgb_normalized.shape[:2]
                x_coords = np.linspace(bounds_latlon['left'], bounds_latlon['right'], width)
                y_coords = np.linspace(bounds_latlon['bottom'], bounds_latlon['top'], height)
                
                # Create heatmap-style visualization like agriculture analysis
                fig = go.Figure()
                
                # Calculate proper zoom level to fit the image bounds
                lat_range = bounds_latlon['top'] - bounds_latlon['bottom']
                lon_range = bounds_latlon['right'] - bounds_latlon['left']
                max_range = max(lat_range, lon_range)
                
                # Calculate appropriate zoom level based on the extent
                if max_range > 1.0:
                    zoom_level = 8
                elif max_range > 0.5:
                    zoom_level = 10
                elif max_range > 0.1:
                    zoom_level = 12
                elif max_range > 0.05:
                    zoom_level = 14
                else:
                    zoom_level = 16
                
                # Create RGB composite heatmap like agriculture analysis
                # Convert RGB to intensity for heatmap display
                rgb_intensity = (rgb_normalized[:, :, 0] * 0.299 + 
                               rgb_normalized[:, :, 1] * 0.587 + 
                               rgb_normalized[:, :, 2] * 0.114)
                
                # Normalize intensity to 0-1 range for better visualization
                rgb_intensity_norm = (rgb_intensity - rgb_intensity.min()) / (rgb_intensity.max() - rgb_intensity.min())
                
                # Add RGB composite as heatmap overlay (like NDVI Analysis Results)
                fig.add_trace(go.Heatmap(
                    z=rgb_intensity_norm,
                    x=x_coords,
                    y=y_coords,
                    colorscale='RdYlGn',  # Use same colorscale as NDVI analysis (Red-Yellow-Green)
                    showscale=True,
                    hoverongaps=False,
                    name='RGB Composite',
                    hovertemplate='<b>RGB Composite</b><br>' +
                                'X Coordinate: %{x:.1f}<br>' +
                                'Y Coordinate: %{y:.1f}<br>' +
                                'Intensity: %{z:.3f}<br>' +
                                '<extra></extra>'
                ))
                
                # Set layout to match NDVI Analysis Results style
                fig.update_layout(
                    title=f"{active_dataset.title()} Image Region - Heatmap View",
                    height=220,
                    margin=dict(l=40, r=60, t=40, b=40),  # Add margins for axes labels
                    font=dict(size=10, color='#495057'),
                    plot_bgcolor='white',
                    paper_bgcolor='white',
                    xaxis=dict(
                        title='X Coordinate',
                        showgrid=True,
                        gridcolor='lightgray',
                        gridwidth=0.5,
                        zeroline=False,
                        showticklabels=True,
                        tickfont=dict(size=9)
                    ),
                    yaxis=dict(
                        title='Y Coordinate',
                        showgrid=True,
                        gridcolor='lightgray',
                        gridwidth=0.5,
                        zeroline=False,
                        showticklabels=True,
                        tickfont=dict(size=9)
                    ),
                    coloraxis=dict(
                        colorbar=dict(
                            title="Intensity",
                            titleside="right",
                            tickmode="linear",
                            tick0=0,
                            dtick=0.2,
                            len=0.8,
                            y=0.5,
                            yanchor="middle"
                        )
                    )
                )
                
            else:
                # Fallback to simple map without RGB composite
                center_lat = (bounds_latlon['top'] + bounds_latlon['bottom']) / 2
                center_lon = (bounds_latlon['left'] + bounds_latlon['right']) / 2
                
                # Calculate proper zoom level to fit the image bounds
                lat_range = bounds_latlon['top'] - bounds_latlon['bottom']
                lon_range = bounds_latlon['right'] - bounds_latlon['left']
                max_range = max(lat_range, lon_range)
                
                # Calculate appropriate zoom level based on the extent
                if max_range > 1.0:
                    zoom_level = 8
                elif max_range > 0.5:
                    zoom_level = 10
                elif max_range > 0.1:
                    zoom_level = 12
                elif max_range > 0.05:
                    zoom_level = 14
                else:
                    zoom_level = 16
                
                fig = go.Figure()
                
                # Add a marker for the image location
                fig.add_trace(go.Scattermapbox(
                    lat=[center_lat],
                    lon=[center_lon],
                    mode='markers',
                    marker=dict(size=15, color='red'),
                    name=f'{active_dataset.title()} Data',
                    hovertemplate=f'<b>{active_dataset.title()} Image Location</b><br>' +
                                'Latitude: %{lat:.6f}<br>' +
                                'Longitude: %{lon:.6f}<br>' +
                                '<extra></extra>'
                ))
                
                # Add bounds rectangle
                fig.add_trace(go.Scattermapbox(
                    lat=[bounds_latlon['bottom'], bounds_latlon['top'], bounds_latlon['top'], bounds_latlon['bottom'], bounds_latlon['bottom']],
                    lon=[bounds_latlon['left'], bounds_latlon['left'], bounds_latlon['right'], bounds_latlon['right'], bounds_latlon['left']],
                    mode='lines',
                    line=dict(color='green', width=2),
                    name='Image Bounds',
                    hoverinfo='skip'
                ))
                
                # Set map layout with Google Maps style
                fig.update_layout(
                    mapbox=dict(
                        style="satellite",
                        center=dict(lat=center_lat, lon=center_lon),
                        zoom=zoom_level  # Dynamic zoom based on image extent
                    ),
                    title=f"{active_dataset.title()} Image Region - Google Maps Style",
                    height=220,
                    margin=dict(l=0, r=0, t=25, b=0),
                    font=dict(size=10, color='#495057'),
                    plot_bgcolor='rgba(0,0,0,0)',
                    paper_bgcolor='rgba(0,0,0,0)',
                    xaxis=dict(showgrid=False, zeroline=False, showticklabels=False),
                    yaxis=dict(showgrid=False, zeroline=False, showticklabels=False)
                )
            
            # Add bounds rectangle
            fig.add_shape(
                type="rect",
                x0=bounds.left, y0=bounds.bottom,
                x1=bounds.right, y1=bounds.top,
                line=dict(color="#28a745", width=2),
                fillcolor="rgba(40, 167, 69, 0.05)"
            )
            
            fig.update_layout(
                title=f"{active_dataset.title()} Image Region",
                xaxis_title="Longitude",
                yaxis_title="Latitude",
                height=220,
                margin=dict(l=0, r=0, t=25, b=0),
                plot_bgcolor='rgba(0,0,0,0)',
                paper_bgcolor='rgba(0,0,0,0)',
                font=dict(size=10, color='#495057')
            )
            
            return dcc.Graph(figure=fig, id='map-plot', config={'displayModeBar': True})
            
        except Exception as e:
            # Fallback to bounds visualization
            fig.add_shape(
                type="rect",
                x0=bounds.left, y0=bounds.bottom,
                x1=bounds.right, y1=bounds.top,
                line=dict(color="#28a745", width=2),
                fillcolor="rgba(40, 167, 69, 0.1)"
            )
            
            # Add center point
            center_lat = (bounds.top + bounds.bottom) / 2
            center_lon = (bounds.left + bounds.right) / 2
            
            fig.add_trace(go.Scatter(
                x=[center_lon],
                y=[center_lat],
                mode='markers',
                marker=dict(size=8, color='#dc3545'),
                name=f'{active_dataset.title()} Data'
            ))
            
            fig.update_layout(
                title=f"{active_dataset.title()} Image Region",
                xaxis_title="Longitude",
                yaxis_title="Latitude",
                height=220,
                margin=dict(l=0, r=0, t=25, b=0),
                plot_bgcolor='rgba(0,0,0,0)',
                paper_bgcolor='rgba(0,0,0,0)',
                font=dict(size=10, color='#495057')
            )
            
            # Center the map with some padding
            padding = max(bounds.right - bounds.left, bounds.top - bounds.bottom) * 0.1
            fig.update_xaxes(range=[bounds.left - padding, bounds.right + padding])
            fig.update_yaxes(range=[bounds.bottom - padding, bounds.top + padding])
            
            return dcc.Graph(figure=fig, id='map-plot', config={'displayModeBar': True})
        
    except Exception as e:
        return html.Div([
            html.I(className="fas fa-exclamation-triangle", style={'fontSize': '20px', 'color': '#dc3545', 'marginBottom': '6px'}),
            html.H5("Error", style={'color': '#dc3545', 'marginBottom': '4px', 'fontSize': '12px'}),
            html.P(f"Error: {str(e)}", style={'color': '#6c757d', 'fontSize': '10px'})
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
            line=dict(color='#28a745', width=2),
            marker=dict(size=5, color='#28a745')
        )).update_layout(
            title="Vegetation Index Time Series",
            xaxis_title="Time (days)",
            yaxis_title="Index Value",
            height=260,
            plot_bgcolor='rgba(0,0,0,0)',
            paper_bgcolor='rgba(0,0,0,0)',
            font=dict(size=10, color='#495057'),
            title_font_size=12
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
        line=dict(color='#28a745', width=2),
        marker=dict(size=4, color='#28a745')
    )).update_layout(
        title="Vegetation Index Time Series",
        xaxis_title="Time (days)",
        yaxis_title="Index Value",
        height=260,
        plot_bgcolor='rgba(0,0,0,0)',
        paper_bgcolor='rgba(0,0,0,0)',
        font=dict(size=10, color='#495057'),
        title_font_size=12
    )

# Callback for full-screen map modal
@app.callback(
    [Output('map-modal', 'is_open'),
     Output('full-map-container', 'children')],
    [Input('expand-map-btn', 'n_clicks'),
     Input('close-map-modal', 'n_clicks')],
    [State('map-modal', 'is_open')]
)
def toggle_map_modal(expand_clicks, close_clicks, is_open):
    ctx = callback_context
    if not ctx.triggered:
        return False, ""
    
    button_id = ctx.triggered[0]['prop_id'].split('.')[0]
    
    if button_id == 'expand-map-btn':
        # Get the current map content and create a larger version
        active_dataset = None
        if uploaded_data['sentinel2']['file_path']:
            active_dataset = 'sentinel2'
        elif uploaded_data['hyperspectral']['file_path']:
            active_dataset = 'hyperspectral'
        elif uploaded_data['drone']['file_path']:
            active_dataset = 'drone'
        
        if active_dataset and GEOSPATIAL_AVAILABLE:
            # Create a larger version of the map with error checking
            try:
                raster_info = uploaded_data[active_dataset].get('raster_info')
                if not raster_info:
                    return True, html.Div([
                        html.I(className="fas fa-exclamation-triangle", style={'fontSize': '32px', 'color': '#ffc107', 'marginBottom': '10px'}),
                        html.H5("Data Processing Error", style={'color': '#6c757d', 'marginBottom': '4px', 'fontSize': '14px'}),
                        html.P("Raster information not available. Please re-upload the file.", 
                              style={'color': '#adb5bd', 'fontSize': '11px'})
                    ], style={'textAlign': 'center'})
                
                bounds = raster_info.get('bounds')
                file_path = uploaded_data[active_dataset].get('file_path')
                band_mapping = uploaded_data[active_dataset].get('band_mapping', {})
                
                if not bounds or not file_path:
                    return True, html.Div([
                        html.I(className="fas fa-exclamation-triangle", style={'fontSize': '32px', 'color': '#ffc107', 'marginBottom': '10px'}),
                        html.H5("Data Processing Error", style={'color': '#6c757d', 'marginBottom': '4px', 'fontSize': '14px'}),
                        html.P("Required data not available. Please re-upload the file.", 
                              style={'color': '#adb5bd', 'fontSize': '11px'})
                    ], style={'textAlign': 'center'})
                    
            except (KeyError, TypeError) as e:
                return True, html.Div([
                    html.I(className="fas fa-exclamation-triangle", style={'fontSize': '32px', 'color': '#ffc107', 'marginBottom': '10px'}),
                    html.H5("Data Access Error", style={'color': '#6c757d', 'marginBottom': '4px', 'fontSize': '14px'}),
                    html.P("Error accessing uploaded data. Please re-upload the file.", 
                          style={'color': '#adb5bd', 'fontSize': '11px'})
                ], style={'textAlign': 'center'})
            
            # Create the full-screen map (similar to the main map but larger)
            from rasterio.warp import transform
            
            crs = raster_info['crs']
            if crs and str(crs) != 'EPSG:4326':
                left_lon, bottom_lat = transform(crs, 'EPSG:4326', [bounds.left], [bounds.bottom])
                right_lon, top_lat = transform(crs, 'EPSG:4326', [bounds.right], [bounds.top])
                bounds_latlon = {
                    'left': left_lon[0], 'right': right_lon[0], 
                    'bottom': bottom_lat[0], 'top': top_lat[0]
                }
            else:
                bounds_latlon = {
                    'left': bounds.left, 'right': bounds.right,
                    'bottom': bounds.bottom, 'top': bounds.top
                }
            
            center_lat = (bounds_latlon['top'] + bounds_latlon['bottom']) / 2
            center_lon = (bounds_latlon['left'] + bounds_latlon['right']) / 2
            
            fig = go.Figure()
            
            # Calculate proper zoom level to fit the image bounds
            lat_range = bounds_latlon['top'] - bounds_latlon['bottom']
            lon_range = bounds_latlon['right'] - bounds_latlon['left']
            max_range = max(lat_range, lon_range)
            
            # Calculate appropriate zoom level based on the extent
            if max_range > 1.0:
                zoom_level = 8
            elif max_range > 0.5:
                zoom_level = 10
            elif max_range > 0.1:
                zoom_level = 12
            elif max_range > 0.05:
                zoom_level = 14
            else:
                zoom_level = 16
            
            # Try to create RGB composite for full-screen view
            if 'Red' in band_mapping and 'Green' in band_mapping and 'Blue' in band_mapping:
                # Create RGB composite for full-screen view
                rgb_data = raster_processor.read_bands(file_path, [
                    band_mapping['Red'], 
                    band_mapping['Green'], 
                    band_mapping['Blue']
                ])[0]
                
                # Resample for full-screen view (higher resolution)
                if rgb_data.shape[1] > 1000 or rgb_data.shape[2] > 1000:
                    scale_factor = min(1000 / rgb_data.shape[1], 1000 / rgb_data.shape[2])
                    new_height = int(rgb_data.shape[1] * scale_factor)
                    new_width = int(rgb_data.shape[2] * scale_factor)
                    
                    rgb_resampled = np.zeros((3, new_height, new_width))
                    for i in range(3):
                        y_indices = np.linspace(0, rgb_data.shape[1]-1, new_height).astype(int)
                        x_indices = np.linspace(0, rgb_data.shape[2]-1, new_width).astype(int)
                        rgb_resampled[i] = rgb_data[i][np.ix_(y_indices, x_indices)]
                    rgb_data = rgb_resampled
                
                # Normalize to 0-255 range
                rgb_normalized = np.zeros((rgb_data.shape[1], rgb_data.shape[2], 3), dtype=np.uint8)
                for i in range(3):
                    band_data = rgb_data[i]
                    if raster_info['nodata'] is not None:
                        band_data = np.where(band_data == raster_info['nodata'], np.nan, band_data)
                    
                    min_val = np.nanmin(band_data)
                    max_val = np.nanmax(band_data)
                    
                    if max_val > min_val:
                        normalized = ((band_data - min_val) / (max_val - min_val) * 255).astype(np.uint8)
                        rgb_normalized[:, :, i] = normalized
                
                # Create RGB composite heatmap for full-screen view (like agriculture analysis)
                # Convert RGB to intensity for heatmap display
                rgb_intensity = (rgb_normalized[:, :, 0] * 0.299 + 
                               rgb_normalized[:, :, 1] * 0.587 + 
                               rgb_normalized[:, :, 2] * 0.114)
                
                # Normalize intensity to 0-1 range for better visualization
                rgb_intensity_norm = (rgb_intensity - rgb_intensity.min()) / (rgb_intensity.max() - rgb_intensity.min())
                
                # Create coordinate arrays for full-screen view
                height, width = rgb_normalized.shape[:2]
                x_coords = np.linspace(bounds_latlon['left'], bounds_latlon['right'], width)
                y_coords = np.linspace(bounds_latlon['bottom'], bounds_latlon['top'], height)
                
                # Add RGB composite as heatmap overlay for full-screen view (like NDVI Analysis Results)
                fig.add_trace(go.Heatmap(
                    z=rgb_intensity_norm,
                    x=x_coords,
                    y=y_coords,
                    colorscale='RdYlGn',  # Use same colorscale as NDVI analysis
                    showscale=True,
                    hoverongaps=False,
                    name='RGB Composite',
                    hovertemplate='<b>RGB Composite</b><br>' +
                                'X Coordinate: %{x:.1f}<br>' +
                                'Y Coordinate: %{y:.1f}<br>' +
                                'Intensity: %{z:.3f}<br>' +
                                '<extra></extra>'
                ))
            
            # Add bounds rectangle
            fig.add_trace(go.Scattermapbox(
                lat=[bounds_latlon['bottom'], bounds_latlon['top'], bounds_latlon['top'], bounds_latlon['bottom'], bounds_latlon['bottom']],
                lon=[bounds_latlon['left'], bounds_latlon['left'], bounds_latlon['right'], bounds_latlon['right'], bounds_latlon['left']],
                mode='lines',
                line=dict(color='red', width=3),
                name='Image Bounds',
                hoverinfo='skip'
            ))
            
            # Add center marker
            fig.add_trace(go.Scattermapbox(
                lat=[center_lat],
                lon=[center_lon],
                mode='markers',
                marker=dict(size=20, color='red'),
                name=f'{active_dataset.title()} Data',
                hovertemplate=f'<b>{active_dataset.title()} Image Location</b><br>' +
                            'Latitude: %{lat:.6f}<br>' +
                            'Longitude: %{lon:.6f}<br>' +
                            '<extra></extra>'
            ))
            
            fig.update_layout(
                mapbox=dict(
                    style="satellite",
                    center=dict(lat=center_lat, lon=center_lon),
                    zoom=zoom_level,  # Dynamic zoom based on image extent
                    bearing=0,
                    pitch=0
                ),
                title=f"{active_dataset.title()} Image Region - Heatmap View",
                height=600,
                margin=dict(l=0, r=0, t=40, b=0),
                font=dict(size=12, color='#495057'),
                plot_bgcolor='rgba(0,0,0,0)',
                paper_bgcolor='rgba(0,0,0,0)',
                xaxis=dict(showgrid=False, zeroline=False, showticklabels=False),
                yaxis=dict(showgrid=False, zeroline=False, showticklabels=False)
            )
            
            full_map = dcc.Graph(figure=fig, id='full-map-plot', config={'displayModeBar': True})
            return True, full_map
        else:
            return True, html.Div([
                html.I(className="fas fa-exclamation-triangle", style={'fontSize': '48px', 'color': '#ffc107', 'marginBottom': '20px'}),
                html.H3("No Data Available", style={'color': '#6c757d', 'marginBottom': '10px'}),
                html.P("Please upload a TIFF file to view the full map", style={'color': '#adb5bd'})
            ], style={'textAlign': 'center', 'padding': '50px'})
    
    elif button_id == 'close-map-modal':
        return False, ""
    
    return is_open, ""

# Callback to show/hide single band selection
@app.callback(
    Output('single-band-container', 'style'),
    Input('view-mode-radio', 'value')
)
def toggle_single_band_container(view_mode):
    if view_mode == 'single':
        return {'display': 'block'}
    else:
        return {'display': 'none'}

# Callback to update single band dropdown options
@app.callback(
    Output('single-band-dropdown', 'options'),
    Input('active-dataset-dropdown', 'value')
)
def update_single_band_options(active_dataset):
    try:
        if active_dataset and active_dataset in uploaded_data:
            band_mapping = uploaded_data[active_dataset].get('band_mapping', {})
            if band_mapping:
                options = [{'label': f"{name} (Band {idx})", 'value': idx} for name, idx in band_mapping.items()]
                return options
    except (KeyError, TypeError):
        pass
    return []


if __name__ == '__main__':
    app.run_server(debug=True, host='0.0.0.0', port=8050)
