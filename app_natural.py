"""
Multi-fusion Geospatial Analytics Platform - Natural Green Theme
Professional agriculture-focused dashboard with sophisticated design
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

# Initialize Dash app with natural theme
app = dash.Dash(__name__, external_stylesheets=[
    dbc.themes.BOOTSTRAP,
    "https://cdnjs.cloudflare.com/ajax/libs/font-awesome/6.4.0/css/all.min.css",
    "https://fonts.googleapis.com/css2?family=Poppins:wght@300;400;500;600;700&family=Source+Sans+Pro:wght@300;400;600;700&display=swap"
])
app.title = "AgriGeo Analytics Platform"

# Custom CSS for natural, professional styling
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
                font-family: 'Poppins', 'Source Sans Pro', -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif;
            }
            
            body {
                background: linear-gradient(135deg, #f0f8f0 0%, #e8f5e8 50%, #f0f8f0 100%);
                margin: 0;
                padding: 0;
                min-height: 100vh;
            }
            
            .main-container {
                background: rgba(255, 255, 255, 0.98);
                backdrop-filter: blur(10px);
                border-radius: 0;
                margin: 0;
                box-shadow: 0 0 0 rgba(0, 0, 0, 0);
                overflow: hidden;
                min-height: 100vh;
            }
            
            .glass-card {
                background: rgba(255, 255, 255, 0.95);
                backdrop-filter: blur(10px);
                border: 1px solid rgba(76, 175, 80, 0.1);
                border-radius: 12px;
                box-shadow: 0 4px 20px rgba(76, 175, 80, 0.08);
            }
            
            .upload-zone {
                background: linear-gradient(135deg, rgba(255, 255, 255, 0.9) 0%, rgba(248, 255, 248, 0.9) 100%);
                border: 2px dashed #a5d6a7;
                border-radius: 8px;
                transition: all 0.3s ease;
                cursor: pointer;
            }
            
            .upload-zone:hover {
                border-color: #4caf50;
                background: linear-gradient(135deg, rgba(76, 175, 80, 0.05) 0%, rgba(76, 175, 80, 0.1) 100%);
                transform: translateY(-1px);
            }
            
            .metric-card {
                background: linear-gradient(135deg, #2e7d32 0%, #388e3c 50%, #4caf50 100%);
                color: white;
                border-radius: 12px;
                padding: 20px;
                text-align: center;
                box-shadow: 0 6px 20px rgba(46, 125, 50, 0.25);
                transition: transform 0.3s ease;
                border: 1px solid rgba(76, 175, 80, 0.2);
            }
            
            .metric-card:hover {
                transform: translateY(-3px);
                box-shadow: 0 8px 25px rgba(46, 125, 50, 0.35);
            }
            
            .btn-natural {
                background: linear-gradient(135deg, #4caf50 0%, #66bb6a 100%);
                border: none;
                border-radius: 8px;
                padding: 10px 20px;
                font-weight: 500;
                color: white;
                transition: all 0.3s ease;
                box-shadow: 0 3px 10px rgba(76, 175, 80, 0.3);
                font-size: 14px;
            }
            
            .btn-natural:hover {
                transform: translateY(-1px);
                box-shadow: 0 5px 15px rgba(76, 175, 80, 0.4);
                color: white;
                background: linear-gradient(135deg, #388e3c 0%, #4caf50 100%);
            }
            
            .btn-secondary-natural {
                background: linear-gradient(135deg, #8bc34a 0%, #9ccc65 100%);
                border: none;
                border-radius: 8px;
                padding: 10px 20px;
                font-weight: 500;
                color: white;
                transition: all 0.3s ease;
                box-shadow: 0 3px 10px rgba(139, 195, 74, 0.3);
                font-size: 14px;
            }
            
            .btn-secondary-natural:hover {
                transform: translateY(-1px);
                box-shadow: 0 5px 15px rgba(139, 195, 74, 0.4);
                color: white;
                background: linear-gradient(135deg, #689f38 0%, #8bc34a 100%);
            }
            
            .status-indicator {
                width: 8px;
                height: 8px;
                border-radius: 50%;
                display: inline-block;
                margin-right: 6px;
            }
            
            .status-online { background: #4caf50; }
            .status-processing { background: #ff9800; }
            .status-offline { background: #f44336; }
            
            .sidebar {
                background: linear-gradient(180deg, rgba(255, 255, 255, 0.98) 0%, rgba(248, 255, 248, 0.95) 100%);
                backdrop-filter: blur(10px);
                border-right: 1px solid rgba(76, 175, 80, 0.1);
            }
            
            .main-content {
                background: rgba(255, 255, 255, 0.95);
                backdrop-filter: blur(10px);
            }
            
            .chart-container {
                background: rgba(255, 255, 255, 0.95);
                border-radius: 12px;
                padding: 20px;
                box-shadow: 0 4px 15px rgba(76, 175, 80, 0.08);
                border: 1px solid rgba(76, 175, 80, 0.1);
            }
            
            .nav-item {
                padding: 12px 16px;
                border-radius: 8px;
                margin: 2px 0;
                transition: all 0.3s ease;
                cursor: pointer;
                font-size: 14px;
            }
            
            .nav-item:hover {
                background: rgba(76, 175, 80, 0.08);
                transform: translateX(2px);
            }
            
            .nav-item.active {
                background: linear-gradient(135deg, #2e7d32 0%, #4caf50 100%);
                color: white;
                box-shadow: 0 3px 10px rgba(46, 125, 50, 0.3);
            }
            
            .header-gradient {
                background: linear-gradient(135deg, #1b5e20 0%, #2e7d32 50%, #388e3c 100%);
            }
            
            .section-title {
                color: #1b5e20;
                font-weight: 600;
                font-size: 16px;
                margin-bottom: 16px;
            }
            
            .card-header-natural {
                background: linear-gradient(135deg, #2e7d32 0%, #4caf50 100%);
                color: white;
                border-radius: 8px 8px 0 0;
                padding: 16px 20px;
                font-weight: 600;
            }
            
            .upload-icon {
                color: #4caf50;
                font-size: 24px;
                margin-bottom: 8px;
            }
            
            .upload-title {
                color: #2e7d32;
                font-weight: 600;
                font-size: 14px;
                margin-bottom: 4px;
            }
            
            .upload-subtitle {
                color: #666;
                font-size: 12px;
                margin-bottom: 12px;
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

# App layout with natural green theme
app.layout = html.Div([
    # Main container
    html.Div([
        # Header with natural gradient
        html.Div([
            html.Div([
                html.Div([
                    html.I(className="fas fa-seedling", style={'fontSize': '28px', 'color': 'white', 'marginRight': '12px'}),
                    html.Div([
                        html.H1("AgriGeo Analytics Platform", 
                               style={'margin': '0', 'fontSize': '24px', 'fontWeight': '600', 'color': 'white'}),
                        html.P("Advanced Agriculture & Environmental Analysis", 
                              style={'margin': '0', 'fontSize': '14px', 'color': 'rgba(255,255,255,0.9)', 'fontWeight': '400'})
                    ])
                ], style={'display': 'flex', 'alignItems': 'center'}),
                
                # Status indicators
                html.Div([
                    html.Div([
                        html.Span(className="status-indicator status-online"),
                        html.Span("System Active", style={'fontSize': '13px', 'fontWeight': '500', 'color': 'white'})
                    ], style={'marginRight': '20px'}),
                    html.Div([
                        html.I(className="fas fa-bell", style={'fontSize': '16px', 'color': 'rgba(255,255,255,0.8)', 'cursor': 'pointer'})
                    ])
                ], style={'display': 'flex', 'alignItems': 'center'})
            ], style={'display': 'flex', 'justifyContent': 'space-between', 'alignItems': 'center', 'padding': '16px 24px'})
        ], className="header-gradient"),
        
        # Main content area
        html.Div([
            dbc.Row([
                # Left sidebar
                dbc.Col([
                    html.Div([
                        # Navigation
                        html.Div([
                            html.H6("NAVIGATION", style={'color': '#666', 'fontSize': '11px', 'fontWeight': '600', 'letterSpacing': '0.5px', 'marginBottom': '12px', 'textTransform': 'uppercase'}),
                            html.Div([
                                html.Div([
                                    html.I(className="fas fa-chart-line", style={'marginRight': '10px', 'color': 'white', 'fontSize': '14px'}),
                                    html.Span("Dashboard", style={'fontWeight': '500', 'fontSize': '14px'})
                                ], className="nav-item active"),
                                html.Div([
                                    html.I(className="fas fa-cloud-upload-alt", style={'marginRight': '10px', 'color': '#666', 'fontSize': '14px'}),
                                    html.Span("Data Upload", style={'fontWeight': '500', 'fontSize': '14px'})
                                ], className="nav-item"),
                                html.Div([
                                    html.I(className="fas fa-microscope", style={'marginRight': '10px', 'color': '#666', 'fontSize': '14px'}),
                                    html.Span("Analysis", style={'fontWeight': '500', 'fontSize': '14px'})
                                ], className="nav-item"),
                                html.Div([
                                    html.I(className="fas fa-cog", style={'marginRight': '10px', 'color': '#666', 'fontSize': '14px'}),
                                    html.Span("Settings", style={'fontWeight': '500', 'fontSize': '14px'})
                                ], className="nav-item")
                            ])
                        ], style={'marginBottom': '24px'}),
                        
                        # Quick stats
                        html.Div([
                            html.H6("SYSTEM STATUS", style={'color': '#666', 'fontSize': '11px', 'fontWeight': '600', 'letterSpacing': '0.5px', 'marginBottom': '12px', 'textTransform': 'uppercase'}),
                            html.Div([
                                html.Div([
                                    html.Div([
                                        html.I(className="fas fa-database", style={'fontSize': '20px', 'color': '#4caf50'}),
                                        html.Div([
                                            html.H4("3", style={'margin': '0', 'fontSize': '20px', 'fontWeight': '600', 'color': '#2e7d32'}),
                                            html.P("Datasets", style={'margin': '0', 'fontSize': '11px', 'color': '#666'})
                                        ], style={'marginLeft': '10px'})
                                    ], style={'display': 'flex', 'alignItems': 'center', 'padding': '12px', 'background': 'rgba(76, 175, 80, 0.05)', 'borderRadius': '8px', 'marginBottom': '8px'}),
                                    
                                    html.Div([
                                        html.I(className="fas fa-chart-bar", style={'fontSize': '20px', 'color': '#8bc34a'}),
                                        html.Div([
                                            html.H4("12", style={'margin': '0', 'fontSize': '20px', 'fontWeight': '600', 'color': '#2e7d32'}),
                                            html.P("Analyses", style={'margin': '0', 'fontSize': '11px', 'color': '#666'})
                                        ], style={'marginLeft': '10px'})
                                    ], style={'display': 'flex', 'alignItems': 'center', 'padding': '12px', 'background': 'rgba(139, 195, 74, 0.05)', 'borderRadius': '8px', 'marginBottom': '8px'}),
                                    
                                    html.Div([
                                        html.I(className="fas fa-map", style={'fontSize': '20px', 'color': '#689f38'}),
                                        html.Div([
                                            html.H4("5", style={'margin': '0', 'fontSize': '20px', 'fontWeight': '600', 'color': '#2e7d32'}),
                                            html.P("Maps", style={'margin': '0', 'fontSize': '11px', 'color': '#666'})
                                        ], style={'marginLeft': '10px'})
                                    ], style={'display': 'flex', 'alignItems': 'center', 'padding': '12px', 'background': 'rgba(104, 159, 56, 0.05)', 'borderRadius': '8px'})
                                ])
                            ])
                        ])
                    ], className="sidebar", style={'padding': '20px', 'height': '100%'})
                ], width=3),
                
                # Main content area
                dbc.Col([
                    html.Div([
                        # Top metrics row
                        dbc.Row([
                            dbc.Col([
                                html.Div([
                                    html.Div([
                                        html.I(className="fas fa-satellite", style={'fontSize': '24px', 'color': 'white'}),
                                        html.Div([
                                            html.H3("Sentinel-2", style={'margin': '0', 'fontSize': '16px', 'fontWeight': '600'}),
                                            html.P("Multi-band Imagery", style={'margin': '0', 'fontSize': '12px', 'opacity': '0.9'})
                                        ], style={'marginLeft': '12px'})
                                    ], style={'display': 'flex', 'alignItems': 'center', 'marginBottom': '12px'}),
                                    html.Div([
                                        html.H2("6", style={'margin': '0', 'fontSize': '28px', 'fontWeight': '700'}),
                                        html.P("Available Bands", style={'margin': '0', 'fontSize': '12px', 'opacity': '0.9'})
                                    ])
                                ], className="metric-card")
                            ], width=3),
                            dbc.Col([
                                html.Div([
                                    html.Div([
                                        html.I(className="fas fa-microscope", style={'fontSize': '24px', 'color': 'white'}),
                                        html.Div([
                                            html.H3("Hyperspectral", style={'margin': '0', 'fontSize': '16px', 'fontWeight': '600'}),
                                            html.P("High Resolution", style={'margin': '0', 'fontSize': '12px', 'opacity': '0.9'})
                                        ], style={'marginLeft': '12px'})
                                    ], style={'display': 'flex', 'alignItems': 'center', 'marginBottom': '12px'}),
                                    html.Div([
                                        html.H2("50+", style={'margin': '0', 'fontSize': '28px', 'fontWeight': '700'}),
                                        html.P("Spectral Bands", style={'margin': '0', 'fontSize': '12px', 'opacity': '0.9'})
                                    ])
                                ], className="metric-card")
                            ], width=3),
                            dbc.Col([
                                html.Div([
                                    html.Div([
                                        html.I(className="fas fa-drone", style={'fontSize': '24px', 'color': 'white'}),
                                        html.Div([
                                            html.H3("Drone", style={'margin': '0', 'fontSize': '16px', 'fontWeight': '600'}),
                                            html.P("Validation Data", style={'margin': '0', 'fontSize': '12px', 'opacity': '0.9'})
                                        ], style={'marginLeft': '12px'})
                                    ], style={'display': 'flex', 'alignItems': 'center', 'marginBottom': '12px'}),
                                    html.Div([
                                        html.H2("3", style={'margin': '0', 'fontSize': '28px', 'fontWeight': '700'}),
                                        html.P("RGB Channels", style={'margin': '0', 'fontSize': '12px', 'opacity': '0.9'})
                                    ])
                                ], className="metric-card")
                            ], width=3),
                            dbc.Col([
                                html.Div([
                                    html.Div([
                                        html.I(className="fas fa-chart-line", style={'fontSize': '24px', 'color': 'white'}),
                                        html.Div([
                                            html.H3("Analyses", style={'margin': '0', 'fontSize': '16px', 'fontWeight': '600'}),
                                            html.P("Completed", style={'margin': '0', 'fontSize': '12px', 'opacity': '0.9'})
                                        ], style={'marginLeft': '12px'})
                                    ], style={'display': 'flex', 'alignItems': 'center', 'marginBottom': '12px'}),
                                    html.Div([
                                        html.H2("8", style={'margin': '0', 'fontSize': '28px', 'fontWeight': '700'}),
                                        html.P("Vegetation Indices", style={'margin': '0', 'fontSize': '12px', 'opacity': '0.9'})
                                    ])
                                ], className="metric-card")
                            ], width=3)
                        ], className="mb-3"),
                        
                        # Main content grid
                        dbc.Row([
                            # Data upload section
                            dbc.Col([
                                html.Div([
                                    html.H5([
                                        html.I(className="fas fa-cloud-upload-alt", style={'marginRight': '10px', 'color': '#2e7d32'}),
                                        "Data Upload & Management"
                                    ], className="section-title"),
                                    
                                    # Upload zones
                                    html.Div([
                                        html.Div([
                                            html.Div([
                                                html.I(className="fas fa-satellite upload-icon"),
                                                html.H6("Sentinel-2 Imagery", className="upload-title"),
                                                html.P("Multi-band TIFF files", className="upload-subtitle")
                                            ], style={'textAlign': 'center', 'marginBottom': '12px'}),
                                            dcc.Upload(
                                                id='upload-sentinel2',
                                                children=html.Div([
                                                    html.I(className="fas fa-cloud-upload-alt", style={'fontSize': '28px', 'color': '#4caf50', 'marginBottom': '8px'}),
                                                    html.Br(),
                                                    html.Span("Drop files here or ", style={'color': '#666', 'fontSize': '13px'}),
                                                    html.Span("browse", style={'color': '#4caf50', 'fontWeight': '600', 'textDecoration': 'underline', 'fontSize': '13px'})
                                                ]),
                                                style={
                                                    'width': '100%',
                                                    'height': '100px',
                                                    'lineHeight': '100px',
                                                    'textAlign': 'center',
                                                    'border': '2px dashed #a5d6a7',
                                                    'borderRadius': '8px',
                                                    'cursor': 'pointer',
                                                    'transition': 'all 0.3s ease',
                                                    'background': 'rgba(76, 175, 80, 0.03)'
                                                },
                                                multiple=False
                                            ),
                                            html.Div(id='sentinel2-status', className="mt-2")
                                        ], className="upload-zone", style={'padding': '16px', 'marginBottom': '16px'}),
                                        
                                        html.Div([
                                            html.Div([
                                                html.I(className="fas fa-microscope upload-icon"),
                                                html.H6("Hyperspectral Imagery", className="upload-title"),
                                                html.P("High-spectral resolution TIFF", className="upload-subtitle")
                                            ], style={'textAlign': 'center', 'marginBottom': '12px'}),
                                            dcc.Upload(
                                                id='upload-hyperspectral',
                                                children=html.Div([
                                                    html.I(className="fas fa-cloud-upload-alt", style={'fontSize': '28px', 'color': '#8bc34a', 'marginBottom': '8px'}),
                                                    html.Br(),
                                                    html.Span("Drop files here or ", style={'color': '#666', 'fontSize': '13px'}),
                                                    html.Span("browse", style={'color': '#8bc34a', 'fontWeight': '600', 'textDecoration': 'underline', 'fontSize': '13px'})
                                                ]),
                                                style={
                                                    'width': '100%',
                                                    'height': '100px',
                                                    'lineHeight': '100px',
                                                    'textAlign': 'center',
                                                    'border': '2px dashed #a5d6a7',
                                                    'borderRadius': '8px',
                                                    'cursor': 'pointer',
                                                    'transition': 'all 0.3s ease',
                                                    'background': 'rgba(139, 195, 74, 0.03)'
                                                },
                                                multiple=False
                                            ),
                                            html.Div(id='hyperspectral-status', className="mt-2")
                                        ], className="upload-zone", style={'padding': '16px', 'marginBottom': '16px'}),
                                        
                                        html.Div([
                                            html.Div([
                                                html.I(className="fas fa-drone upload-icon"),
                                                html.H6("Drone Imagery", className="upload-title"),
                                                html.P("Validation & labeling data", className="upload-subtitle")
                                            ], style={'textAlign': 'center', 'marginBottom': '12px'}),
                                            dcc.Upload(
                                                id='upload-drone',
                                                children=html.Div([
                                                    html.I(className="fas fa-cloud-upload-alt", style={'fontSize': '28px', 'color': '#689f38', 'marginBottom': '8px'}),
                                                    html.Br(),
                                                    html.Span("Drop files here or ", style={'color': '#666', 'fontSize': '13px'}),
                                                    html.Span("browse", style={'color': '#689f38', 'fontWeight': '600', 'textDecoration': 'underline', 'fontSize': '13px'})
                                                ]),
                                                style={
                                                    'width': '100%',
                                                    'height': '100px',
                                                    'lineHeight': '100px',
                                                    'textAlign': 'center',
                                                    'border': '2px dashed #a5d6a7',
                                                    'borderRadius': '8px',
                                                    'cursor': 'pointer',
                                                    'transition': 'all 0.3s ease',
                                                    'background': 'rgba(104, 159, 56, 0.03)'
                                                },
                                                multiple=False
                                            ),
                                            html.Div(id='drone-status', className="mt-2")
                                        ], className="upload-zone", style={'padding': '16px'})
                                    ])
                                ], className="glass-card", style={'padding': '20px', 'height': 'fit-content'})
                            ], width=6),
                            
                            # Visualization section
                            dbc.Col([
                                html.Div([
                                    html.H5([
                                        html.I(className="fas fa-chart-area", style={'marginRight': '10px', 'color': '#2e7d32'}),
                                        "Real-time Analytics"
                                    ], className="section-title"),
                                    
                                    # Map visualization
                                    html.Div([
                                        html.Div([
                                            html.H6("Geospatial Visualization", style={'marginBottom': '12px', 'fontWeight': '600', 'color': '#2e7d32', 'fontSize': '14px'}),
                                            html.Div(id='map-container', style={
                                                'height': '250px',
                                                'background': 'linear-gradient(135deg, #f8fff8 0%, #f0f8f0 100%)',
                                                'borderRadius': '8px',
                                                'display': 'flex',
                                                'alignItems': 'center',
                                                'justifyContent': 'center',
                                                'border': '1px solid #c8e6c9'
                                            })
                                        ], style={'marginBottom': '20px'}),
                                        
                                        # Analysis buttons
                                        html.Div([
                                            html.H6("Agriculture Analysis", style={'marginBottom': '12px', 'fontWeight': '600', 'color': '#2e7d32', 'fontSize': '14px'}),
                                            dbc.Row([
                                                dbc.Col([
                                                    dbc.Button([
                                                        html.I(className="fas fa-leaf", style={'marginRight': '6px', 'fontSize': '12px'}),
                                                        "NDVI"
                                                    ], id="demo-ndvi-btn", className="w-100 mb-2 btn-natural"),
                                                ], width=6),
                                                dbc.Col([
                                                    dbc.Button([
                                                        html.I(className="fas fa-tint", style={'marginRight': '6px', 'fontSize': '12px'}),
                                                        "NDWI"
                                                    ], id="demo-ndwi-btn", className="w-100 mb-2 btn-secondary-natural"),
                                                ], width=6),
                                                dbc.Col([
                                                    dbc.Button([
                                                        html.I(className="fas fa-tree", style={'marginRight': '6px', 'fontSize': '12px'}),
                                                        "SAVI"
                                                    ], id="demo-savi-btn", className="w-100 mb-2 btn-natural"),
                                                ], width=6),
                                                dbc.Col([
                                                    dbc.Button([
                                                        html.I(className="fas fa-chart-line", style={'marginRight': '6px', 'fontSize': '12px'}),
                                                        "EVI"
                                                    ], id="demo-evi-btn", className="w-100 mb-2 btn-secondary-natural"),
                                                ], width=6)
                                            ]),
                                            html.Div(id='demo-analysis-results')
                                        ])
                                    ])
                                ], className="glass-card", style={'padding': '20px', 'height': 'fit-content'})
                            ], width=6)
                        ]),
                        
                        # Bottom section - Charts and results
                        dbc.Row([
                            dbc.Col([
                                html.Div([
                                    html.H5([
                                        html.I(className="fas fa-chart-bar", style={'marginRight': '10px', 'color': '#2e7d32'}),
                                        "Analysis Results"
                                    ], className="section-title"),
                                    dcc.Graph(id='demo-plot', figure={}, style={'height': '280px'})
                                ], className="chart-container")
                            ], width=12)
                        ], className="mt-3")
                    ], className="main-content", style={'padding': '24px'})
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
            color = "#4caf50"
        elif button_id == 'demo-ndwi-btn':
            index_name = "NDWI"
            index_formula = "(Green - NIR) / (Green + NIR)"
            color_scale = 'Blues'
            icon = "fas fa-tint"
            color = "#2196f3"
        elif button_id == 'demo-savi-btn':
            index_name = "SAVI"
            index_formula = "((NIR - Red) / (NIR + Red + L)) * (1 + L)"
            color_scale = 'RdYlGn'
            icon = "fas fa-tree"
            color = "#8bc34a"
        elif button_id == 'demo-evi-btn':
            index_name = "EVI"
            index_formula = "2.5 * ((NIR - Red) / (NIR + 6*Red - 7.5*Blue + 1))"
            color_scale = 'RdYlGn'
            icon = "fas fa-chart-line"
            color = "#689f38"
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
            height=180,
            margin=dict(l=0, r=0, t=30, b=0),
            font=dict(size=11, color='#2e7d32'),
            plot_bgcolor='rgba(0,0,0,0)',
            paper_bgcolor='rgba(0,0,0,0)'
        )
        
        # Display results
        results = html.Div([
            html.Div([
                html.Div([
                    html.I(className=icon, style={'fontSize': '16px', 'color': color, 'marginRight': '8px'}),
                    html.H6(f"{index_name} Analysis", style={'margin': '0', 'fontWeight': '600', 'color': '#2e7d32', 'fontSize': '14px'})
                ], style={'display': 'flex', 'alignItems': 'center', 'marginBottom': '12px'}),
                html.P([
                    html.Strong("Formula: ", style={'color': '#2e7d32'}),
                    index_formula
                ], style={'marginBottom': '12px', 'fontSize': '12px', 'color': '#666'}),
                dbc.Row([
                    dbc.Col([
                        html.H6("Statistics", style={'fontSize': '12px', 'fontWeight': '600', 'color': '#2e7d32', 'marginBottom': '8px'}),
                        html.Div([
                            html.Div([
                                html.Span("Min: ", style={'fontSize': '11px', 'color': '#666'}),
                                html.Span(f"{stats['min']:.4f}", style={'fontSize': '11px', 'fontWeight': '600', 'color': '#2e7d32'})
                            ], style={'marginBottom': '3px'}),
                            html.Div([
                                html.Span("Max: ", style={'fontSize': '11px', 'color': '#666'}),
                                html.Span(f"{stats['max']:.4f}", style={'fontSize': '11px', 'fontWeight': '600', 'color': '#2e7d32'})
                            ], style={'marginBottom': '3px'}),
                            html.Div([
                                html.Span("Mean: ", style={'fontSize': '11px', 'color': '#666'}),
                                html.Span(f"{stats['mean']:.4f}", style={'fontSize': '11px', 'fontWeight': '600', 'color': '#2e7d32'})
                            ], style={'marginBottom': '3px'}),
                            html.Div([
                                html.Span("Std: ", style={'fontSize': '11px', 'color': '#666'}),
                                html.Span(f"{stats['std']:.4f}", style={'fontSize': '11px', 'fontWeight': '600', 'color': '#2e7d32'})
                            ])
                        ])
                    ], width=6),
                    dbc.Col([
                        dcc.Graph(figure=fig, config={'displayModeBar': False})
                    ], width=6)
                ])
            ], style={'background': 'rgba(255, 255, 255, 0.8)', 'padding': '12px', 'borderRadius': '8px', 'border': '1px solid rgba(76, 175, 80, 0.1)'})
        ], style={'marginTop': '12px'})
        
        return results
        
    except Exception as e:
        return html.Div([
            html.I(className="fas fa-exclamation-triangle", style={'color': '#f44336', 'marginRight': '6px', 'fontSize': '12px'}),
            f"Error: {str(e)}"
        ], style={'color': '#f44336', 'fontSize': '12px', 'marginTop': '12px'})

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
            html.I(className="fas fa-map-marked-alt", style={'fontSize': '36px', 'color': '#c8e6c9', 'marginBottom': '12px'}),
            html.H5("Interactive Map", style={'color': '#666', 'marginBottom': '6px', 'fontSize': '16px'}),
            html.P("Click any analysis button to see geospatial visualization", 
                  style={'color': '#999', 'fontSize': '12px'})
        ], style={'textAlign': 'center'})
    
    try:
        # Create a demo map
        fig = go.Figure()
        
        # Add sample bounds (Beijing area)
        fig.add_shape(
            type="rect",
            x0=116.0, y0=39.0,
            x1=116.1, y1=39.1,
            line=dict(color="#4caf50", width=2),
            fillcolor="rgba(76, 175, 80, 0.1)"
        )
        
        fig.update_layout(
            title="Geospatial Analysis Area",
            xaxis_title="Longitude",
            yaxis_title="Latitude",
            height=250,
            margin=dict(l=0, r=0, t=30, b=0),
            plot_bgcolor='rgba(0,0,0,0)',
            paper_bgcolor='rgba(0,0,0,0)',
            font=dict(size=11, color='#2e7d32')
        )
        
        # Center the map
        fig.update_xaxes(range=[115.9, 116.2])
        fig.update_yaxes(range=[38.9, 39.2])
        
        return dcc.Graph(figure=fig, id='map-plot', config={'displayModeBar': True})
        
    except Exception as e:
        return html.Div([
            html.I(className="fas fa-exclamation-triangle", style={'fontSize': '24px', 'color': '#f44336', 'marginBottom': '8px'}),
            html.H5("Error", style={'color': '#f44336', 'marginBottom': '6px', 'fontSize': '14px'}),
            html.P(f"Error: {str(e)}", style={'color': '#666', 'fontSize': '11px'})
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
            line=dict(color='#4caf50', width=2.5),
            marker=dict(size=6, color='#4caf50')
        )).update_layout(
            title="Vegetation Index Time Series",
            xaxis_title="Time (days)",
            yaxis_title="Index Value",
            height=280,
            plot_bgcolor='rgba(0,0,0,0)',
            paper_bgcolor='rgba(0,0,0,0)',
            font=dict(size=11, color='#2e7d32'),
            title_font_size=14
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
        line=dict(color='#4caf50', width=2.5),
        marker=dict(size=5, color='#4caf50')
    )).update_layout(
        title="Vegetation Index Time Series",
        xaxis_title="Time (days)",
        yaxis_title="Index Value",
        height=280,
        plot_bgcolor='rgba(0,0,0,0)',
        paper_bgcolor='rgba(0,0,0,0)',
        font=dict(size=11, color='#2e7d32'),
        title_font_size=14
    )

if __name__ == '__main__':
    app.run_server(debug=True, host='0.0.0.0', port=8050)
