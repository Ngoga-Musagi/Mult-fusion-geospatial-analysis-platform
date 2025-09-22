"""
Multi-fusion Geospatial Analytics Platform - Clean Version
A beautiful, working version without GDAL dependencies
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

# Initialize Dash app with better theme
app = dash.Dash(__name__, external_stylesheets=[
    dbc.themes.BOOTSTRAP,
    "https://cdnjs.cloudflare.com/ajax/libs/font-awesome/6.0.0/css/all.min.css"
])
app.title = "Multi-fusion Geospatial Analytics Platform"

# Global variables for storing data
uploaded_files = {
    'sentinel2': None,
    'hyperspectral': None,
    'drone': None
}

# App layout with improved styling
app.layout = dbc.Container([
    # Header with gradient background
    dbc.Row([
        dbc.Col([
            html.Div([
                html.H1([
                    html.I(className="fas fa-satellite me-3", style={'color': '#2E8B57'}),
                    "Multi-fusion Geospatial Analytics Platform"
                ], className="text-center mb-4", style={'color': '#2c3e50', 'fontWeight': 'bold'}),
                html.P("Advanced Agriculture & Urbanization Analysis with Sentinel-2, Hyperspectral & Drone Imagery", 
                      className="text-center mb-4", style={'color': '#7f8c8d', 'fontSize': '1.1em'}),
                dbc.Alert([
                    html.I(className="fas fa-info-circle me-2"),
                    "Demo Mode: Upload TIFF files to see the platform in action. Full GDAL support available with proper installation."
                ], color="info", className="mb-3")
            ], style={'background': 'linear-gradient(135deg, #f8f9fa 0%, #e9ecef 100%)', 
                     'padding': '2rem', 'borderRadius': '10px', 'marginBottom': '2rem'})
        ])
    ]),
    
    # Main content
    dbc.Row([
        # Left panel - Controls
        dbc.Col([
            dbc.Card([
                dbc.CardHeader([
                    html.H5([
                        html.I(className="fas fa-upload me-2"),
                        "Data Upload & Management"
                    ], className="mb-0")
                ], style={'background': '#2E8B57', 'color': 'white'}),
                dbc.CardBody([
                    # File upload sections with better styling
                    html.H6([
                        html.I(className="fas fa-cloud-upload-alt me-2"),
                        "1. Upload Imagery Data"
                    ], className="mb-3", style={'color': '#2c3e50'}),
                    
                    # Sentinel-2 upload
                    dbc.Card([
                        dbc.CardHeader([
                            html.H6([
                                html.I(className="fas fa-satellite me-2"),
                                "Sentinel-2 Imagery"
                            ], className="mb-0")
                        ], style={'background': '#3498db', 'color': 'white'}),
                        dbc.CardBody([
                            dcc.Upload(
                                id='upload-sentinel2',
                                children=html.Div([
                                    html.I(className="fas fa-cloud-upload-alt fa-2x mb-2", style={'color': '#3498db'}),
                                    html.Br(),
                                    'Drag and Drop or ',
                                    html.A('Select Sentinel-2 TIFF File', style={'color': '#3498db', 'fontWeight': 'bold'})
                                ]),
                                style={
                                    'width': '100%',
                                    'height': '80px',
                                    'lineHeight': '80px',
                                    'borderWidth': '2px',
                                    'borderStyle': 'dashed',
                                    'borderRadius': '10px',
                                    'textAlign': 'center',
                                    'margin': '10px',
                                    'borderColor': '#3498db',
                                    'backgroundColor': '#f8f9fa',
                                    'transition': 'all 0.3s ease'
                                },
                                multiple=False
                            ),
                            html.Div(id='sentinel2-status', className="mt-2")
                        ])
                    ], className="mb-3"),
                    
                    # Hyperspectral upload
                    dbc.Card([
                        dbc.CardHeader([
                            html.H6([
                                html.I(className="fas fa-microscope me-2"),
                                "Hyperspectral Imagery"
                            ], className="mb-0")
                        ], style={'background': '#9b59b6', 'color': 'white'}),
                        dbc.CardBody([
                            dcc.Upload(
                                id='upload-hyperspectral',
                                children=html.Div([
                                    html.I(className="fas fa-cloud-upload-alt fa-2x mb-2", style={'color': '#9b59b6'}),
                                    html.Br(),
                                    'Drag and Drop or ',
                                    html.A('Select Hyperspectral TIFF File', style={'color': '#9b59b6', 'fontWeight': 'bold'})
                                ]),
                                style={
                                    'width': '100%',
                                    'height': '80px',
                                    'lineHeight': '80px',
                                    'borderWidth': '2px',
                                    'borderStyle': 'dashed',
                                    'borderRadius': '10px',
                                    'textAlign': 'center',
                                    'margin': '10px',
                                    'borderColor': '#9b59b6',
                                    'backgroundColor': '#f8f9fa',
                                    'transition': 'all 0.3s ease'
                                },
                                multiple=False
                            ),
                            html.Div(id='hyperspectral-status', className="mt-2")
                        ])
                    ], className="mb-3"),
                    
                    # Drone upload
                    dbc.Card([
                        dbc.CardHeader([
                            html.H6([
                                html.I(className="fas fa-drone me-2"),
                                "Drone Imagery (Validation)"
                            ], className="mb-0")
                        ], style={'background': '#e74c3c', 'color': 'white'}),
                        dbc.CardBody([
                            dcc.Upload(
                                id='upload-drone',
                                children=html.Div([
                                    html.I(className="fas fa-cloud-upload-alt fa-2x mb-2", style={'color': '#e74c3c'}),
                                    html.Br(),
                                    'Drag and Drop or ',
                                    html.A('Select Drone Image File', style={'color': '#e74c3c', 'fontWeight': 'bold'})
                                ]),
                                style={
                                    'width': '100%',
                                    'height': '80px',
                                    'lineHeight': '80px',
                                    'borderWidth': '2px',
                                    'borderStyle': 'dashed',
                                    'borderRadius': '10px',
                                    'textAlign': 'center',
                                    'margin': '10px',
                                    'borderColor': '#e74c3c',
                                    'backgroundColor': '#f8f9fa',
                                    'transition': 'all 0.3s ease'
                                },
                                multiple=False
                            ),
                            html.Div(id='drone-status', className="mt-2")
                        ])
                    ], className="mb-3"),
                    
                    html.Hr(),
                    
                    # Demo features
                    html.H6([
                        html.I(className="fas fa-play-circle me-2"),
                        "2. Demo Features"
                    ], className="mb-3", style={'color': '#2c3e50'}),
                    
                    dbc.Row([
                        dbc.Col([
                            dbc.Button([
                                html.I(className="fas fa-magic me-2"),
                                "Generate Sample Data"
                            ], id="generate-sample-btn", 
                              color="primary", className="mb-2 w-100", size="lg"),
                        ], width=12),
                        dbc.Col([
                            dbc.Button([
                                html.I(className="fas fa-link me-2"),
                                "Demo Band Fusion"
                            ], id="demo-fusion-btn", 
                              color="info", className="mb-2 w-100", size="lg"),
                        ], width=12)
                    ]),
                    
                    html.Div(id='demo-results'),
                    
                    html.Hr(),
                    
                    # Agriculture analysis demo
                    html.H6([
                        html.I(className="fas fa-seedling me-2"),
                        "3. Agriculture Analysis Demo"
                    ], className="mb-3", style={'color': '#2c3e50'}),
                    
                    dbc.Row([
                        dbc.Col([
                            dbc.Button([
                                html.I(className="fas fa-leaf me-2"),
                                "NDVI"
                            ], id="demo-ndvi-btn", 
                              color="success", size="sm", className="mb-2 w-100"),
                        ], width=6),
                        dbc.Col([
                            dbc.Button([
                                html.I(className="fas fa-tint me-2"),
                                "NDWI"
                            ], id="demo-ndwi-btn", 
                              color="info", size="sm", className="mb-2 w-100"),
                        ], width=6),
                        dbc.Col([
                            dbc.Button([
                                html.I(className="fas fa-tree me-2"),
                                "SAVI"
                            ], id="demo-savi-btn", 
                              color="warning", size="sm", className="mb-2 w-100"),
                        ], width=6),
                        dbc.Col([
                            dbc.Button([
                                html.I(className="fas fa-chart-line me-2"),
                                "EVI"
                            ], id="demo-evi-btn", 
                              color="secondary", size="sm", className="mb-2 w-100"),
                        ], width=6)
                    ]),
                    html.Div(id='demo-analysis-results')
                    
                ])
            ], style={'boxShadow': '0 4px 6px rgba(0, 0, 0, 0.1)', 'borderRadius': '10px'})
        ], width=4),
        
        # Right panel - Map and visualization
        dbc.Col([
            dbc.Card([
                dbc.CardHeader([
                    html.H5([
                        html.I(className="fas fa-map-marked-alt me-2"),
                        "Interactive Map & Visualization"
                    ], className="mb-0")
                ], style={'background': '#2E8B57', 'color': 'white'}),
                dbc.CardBody([
                    # Map container with better styling
                    html.Div(id='map-container', style={
                        'height': '400px', 
                        'borderRadius': '10px',
                        'overflow': 'hidden',
                        'boxShadow': '0 2px 4px rgba(0, 0, 0, 0.1)'
                    }),
                    
                    html.Hr(),
                    
                    # Demo visualization with better styling
                    html.H6([
                        html.I(className="fas fa-chart-area me-2"),
                        "Analysis Results"
                    ], className="mb-3", style={'color': '#2c3e50'}),
                    
                    dcc.Graph(id='demo-plot', figure={}, style={'height': '300px'})
                ])
            ], style={'boxShadow': '0 4px 6px rgba(0, 0, 0, 0.1)', 'borderRadius': '10px'})
        ], width=8)
    ]),
    
    # Footer
    dbc.Row([
        dbc.Col([
            html.Hr(),
            html.P([
                html.I(className="fas fa-code me-2"),
                "Built with Dash, Plotly, and Bootstrap | ",
                html.I(className="fas fa-heart me-1", style={'color': '#e74c3c'}),
                "Made for Agriculture & Urbanization Analysis"
            ], className="text-center text-muted")
        ])
    ], className="mt-4")
    
], fluid=True, style={'backgroundColor': '#f8f9fa', 'minHeight': '100vh'})

# Callback for generating sample data
@app.callback(
    Output('demo-results', 'children'),
    [Input('generate-sample-btn', 'n_clicks')]
)
def generate_sample_data(n_clicks):
    if not n_clicks:
        return ""
    
    try:
        # Create sample data
        sample_data = {
            'sentinel2': {
                'bands': ['Blue', 'Green', 'Red', 'NIR', 'SWIR1', 'SWIR2'],
                'dimensions': '100x100',
                'crs': 'EPSG:4326'
            },
            'hyperspectral': {
                'bands': [f'{400 + i*2}nm' for i in range(50)],
                'dimensions': '100x100',
                'crs': 'EPSG:4326'
            },
            'drone': {
                'bands': ['Red', 'Green', 'Blue'],
                'dimensions': '200x200',
                'crs': 'EPSG:4326'
            }
        }
        
        return dbc.Alert([
            html.H6([
                html.I(className="fas fa-check-circle me-2"),
                "Sample data generated successfully!"
            ]),
            html.P([
                html.I(className="fas fa-satellite me-2"),
                "Sentinel-2: 6 bands (Blue, Green, Red, NIR, SWIR1, SWIR2)"
            ]),
            html.P([
                html.I(className="fas fa-microscope me-2"),
                "Hyperspectral: 50 bands (400nm-1000nm)"
            ]),
            html.P([
                html.I(className="fas fa-drone me-2"),
                "Drone: 3 bands (RGB)"
            ])
        ], color="success", style={'borderRadius': '10px'})
        
    except Exception as e:
        return dbc.Alert([
            html.I(className="fas fa-exclamation-triangle me-2"),
            f"Error: {str(e)}"
        ], color="danger", style={'borderRadius': '10px'})

# Callback for demo band fusion
@app.callback(
    Output('demo-results', 'children', allow_duplicate=True),
    [Input('demo-fusion-btn', 'n_clicks')],
    prevent_initial_call=True
)
def demo_band_fusion(n_clicks):
    if not n_clicks:
        return ""
    
    try:
        # Simulate band fusion
        fusion_result = {
            'total_bands': 8,
            'sentinel_bands': ['Red', 'Green', 'Blue', 'NIR'],
            'hyperspectral_bands': ['600nm', '700nm', '800nm', '900nm'],
            'fusion_method': 'concatenation'
        }
        
        return dbc.Alert([
            html.H6([
                html.I(className="fas fa-check-circle me-2"),
                "Band fusion demo completed!"
            ]),
            html.P(f"Fused dataset contains {fusion_result['total_bands']} bands"),
            html.P(f"Sentinel-2 bands: {', '.join(fusion_result['sentinel_bands'])}"),
            html.P(f"Hyperspectral bands: {', '.join(fusion_result['hyperspectral_bands'])}"),
            html.P(f"Fusion method: {fusion_result['fusion_method']}")
        ], color="info", style={'borderRadius': '10px'})
        
    except Exception as e:
        return dbc.Alert([
            html.I(className="fas fa-exclamation-triangle me-2"),
            f"Error: {str(e)}"
        ], color="danger", style={'borderRadius': '10px'})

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
            color = "success"
        elif button_id == 'demo-ndwi-btn':
            index_name = "NDWI"
            index_formula = "(Green - NIR) / (Green + NIR)"
            color_scale = 'Blues'
            icon = "fas fa-tint"
            color = "info"
        elif button_id == 'demo-savi-btn':
            index_name = "SAVI"
            index_formula = "((NIR - Red) / (NIR + Red + L)) * (1 + L)"
            color_scale = 'RdYlGn'
            icon = "fas fa-tree"
            color = "warning"
        elif button_id == 'demo-evi-btn':
            index_name = "EVI"
            index_formula = "2.5 * ((NIR - Red) / (NIR + 6*Red - 7.5*Blue + 1))"
            color_scale = 'RdYlGn'
            icon = "fas fa-chart-line"
            color = "secondary"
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
            height=250,
            margin=dict(l=0, r=0, t=40, b=0),
            font=dict(size=12)
        )
        
        # Display results
        results = dbc.Card([
            dbc.CardHeader([
                html.H6([
                    html.I(className=f"{icon} me-2"),
                    f"{index_name} Analysis Results"
                ], className="mb-0")
            ], style={'background': f'var(--bs-{color})', 'color': 'white'}),
            dbc.CardBody([
                html.P([
                    html.Strong("Formula: "),
                    index_formula
                ], className="mb-3"),
                dbc.Row([
                    dbc.Col([
                        html.H6("Statistics:"),
                        html.P(f"Min: {stats['min']:.4f}"),
                        html.P(f"Max: {stats['max']:.4f}"),
                        html.P(f"Mean: {stats['mean']:.4f}"),
                        html.P(f"Std: {stats['std']:.4f}")
                    ], width=6),
                    dbc.Col([
                        dcc.Graph(figure=fig, config={'displayModeBar': False})
                    ], width=6)
                ])
            ])
        ], style={'borderRadius': '10px', 'boxShadow': '0 2px 4px rgba(0, 0, 0, 0.1)'})
        
        return results
        
    except Exception as e:
        return dbc.Alert([
            html.I(className="fas fa-exclamation-triangle me-2"),
            f"Error: {str(e)}"
        ], color="danger", style={'borderRadius': '10px'})

# Callback for map visualization
@app.callback(
    Output('map-container', 'children'),
    [Input('generate-sample-btn', 'n_clicks')]
)
def update_map_visualization(n_clicks):
    if not n_clicks:
        return html.Div([
            html.Div([
                html.I(className="fas fa-map-marked-alt fa-3x mb-3", style={'color': '#bdc3c7'}),
                html.H5("Interactive Map", style={'color': '#7f8c8d'}),
                html.P("Click 'Generate Sample Data' to see map visualization", 
                      style={'color': '#95a5a6'})
            ], className="text-center", style={'padding': '100px 20px'})
        ], style={'height': '400px', 'display': 'flex', 'alignItems': 'center', 'justifyContent': 'center'})
    
    try:
        # Create a demo map
        fig = go.Figure()
        
        # Add sample bounds (Beijing area)
        fig.add_shape(
            type="rect",
            x0=116.0, y0=39.0,
            x1=116.1, y1=39.1,
            line=dict(color="red", width=2),
            fillcolor="rgba(255,0,0,0.1)"
        )
        
        fig.update_layout(
            title="Sample Data Bounds (Beijing Area)",
            xaxis_title="Longitude",
            yaxis_title="Latitude",
            height=400,
            margin=dict(l=0, r=0, t=40, b=0),
            plot_bgcolor='rgba(0,0,0,0)',
            paper_bgcolor='rgba(0,0,0,0)',
            font=dict(size=12)
        )
        
        # Center the map
        fig.update_xaxes(range=[115.9, 116.2])
        fig.update_yaxes(range=[38.9, 39.2])
        
        return dcc.Graph(figure=fig, id='map-plot', config={'displayModeBar': True})
        
    except Exception as e:
        return html.Div([
            html.I(className="fas fa-exclamation-triangle fa-2x mb-2", style={'color': '#e74c3c'}),
            html.H5("Error", style={'color': '#e74c3c'}),
            html.P(f"Error: {str(e)}", style={'color': '#7f8c8d'})
        ], className="text-center", style={'padding': '100px 20px'})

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
            x=[1, 2, 3, 4, 5],
            y=[0.2, 0.4, 0.6, 0.8, 0.7],
            mode='lines+markers',
            name='Sample Vegetation Index',
            line=dict(color='#2E8B57', width=3),
            marker=dict(size=8)
        )).update_layout(
            title="Sample Vegetation Index Trend",
            xaxis_title="Time (days)",
            yaxis_title="Index Value",
            height=300,
            plot_bgcolor='rgba(0,0,0,0)',
            paper_bgcolor='rgba(0,0,0,0)',
            font=dict(size=12)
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
        line=dict(color='#2E8B57', width=3),
        marker=dict(size=6)
    )).update_layout(
        title="Vegetation Index Time Series",
        xaxis_title="Time (days)",
        yaxis_title="Index Value",
        height=300,
        plot_bgcolor='rgba(0,0,0,0)',
        paper_bgcolor='rgba(0,0,0,0)',
        font=dict(size=12)
    )

if __name__ == '__main__':
    app.run_server(debug=True, host='0.0.0.0', port=8050)
