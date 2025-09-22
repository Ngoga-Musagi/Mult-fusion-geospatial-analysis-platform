"""
Multi-fusion Geospatial Analytics Platform - Minimal Version
This version works without GDAL for testing the UI and basic functionality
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

# Initialize Dash app
app = dash.Dash(__name__, external_stylesheets=[dbc.themes.BOOTSTRAP])
app.title = "Multi-fusion Geospatial Analytics Platform (Demo)"

# Global variables for storing data
uploaded_files = {
    'sentinel2': None,
    'hyperspectral': None,
    'drone': None
}

# App layout
app.layout = dbc.Container([
    # Header
    dbc.Row([
        dbc.Col([
            html.H1("Multi-fusion Geospatial Analytics Platform", 
                   className="text-center mb-4"),
            dbc.Alert([
                html.H5("⚠️ Demo Mode - GDAL Not Installed"),
                html.P("This is a demonstration version. To enable full TIFF processing, install GDAL using: conda install -c conda-forge gdal")
            ], color="warning", className="mb-3"),
            html.Hr()
        ])
    ]),
    
    # Main content
    dbc.Row([
        # Left panel - Controls
        dbc.Col([
            dbc.Card([
                dbc.CardHeader("Data Upload & Band Management"),
                dbc.CardBody([
                    # File upload sections
                    html.H5("1. Upload Imagery Data"),
                    
                    # Sentinel-2 upload
                    dbc.Card([
                        dbc.CardHeader("Sentinel-2 Imagery"),
                        dbc.CardBody([
                            dcc.Upload(
                                id='upload-sentinel2',
                                children=html.Div([
                                    'Drag and Drop or ',
                                    html.A('Select Sentinel-2 TIFF File')
                                ]),
                                style={
                                    'width': '100%',
                                    'height': '60px',
                                    'lineHeight': '60px',
                                    'borderWidth': '1px',
                                    'borderStyle': 'dashed',
                                    'borderRadius': '5px',
                                    'textAlign': 'center',
                                    'margin': '10px'
                                },
                                multiple=False
                            ),
                            html.Div(id='sentinel2-status', className="mt-2")
                        ])
                    ], className="mb-3"),
                    
                    # Hyperspectral upload
                    dbc.Card([
                        dbc.CardHeader("Hyperspectral Imagery"),
                        dbc.CardBody([
                            dcc.Upload(
                                id='upload-hyperspectral',
                                children=html.Div([
                                    'Drag and Drop or ',
                                    html.A('Select Hyperspectral TIFF File')
                                ]),
                                style={
                                    'width': '100%',
                                    'height': '60px',
                                    'lineHeight': '60px',
                                    'borderWidth': '1px',
                                    'borderStyle': 'dashed',
                                    'borderRadius': '5px',
                                    'textAlign': 'center',
                                    'margin': '10px'
                                },
                                multiple=False
                            ),
                            html.Div(id='hyperspectral-status', className="mt-2")
                        ])
                    ], className="mb-3"),
                    
                    # Drone upload
                    dbc.Card([
                        dbc.CardHeader("Drone Imagery (Validation)"),
                        dbc.CardBody([
                            dcc.Upload(
                                id='upload-drone',
                                children=html.Div([
                                    'Drag and Drop or ',
                                    html.A('Select Drone Image File')
                                ]),
                                style={
                                    'width': '100%',
                                    'height': '60px',
                                    'lineHeight': '60px',
                                    'borderWidth': '1px',
                                    'borderStyle': 'dashed',
                                    'borderRadius': '5px',
                                    'textAlign': 'center',
                                    'margin': '10px'
                                },
                                multiple=False
                            ),
                            html.Div(id='drone-status', className="mt-2")
                        ])
                    ], className="mb-3"),
                    
                    html.Hr(),
                    
                    # Demo features
                    html.H5("2. Demo Features"),
                    
                    dbc.Button("Generate Sample Data", id="generate-sample-btn", 
                              color="primary", className="mb-3"),
                    
                    dbc.Button("Demo Band Fusion", id="demo-fusion-btn", 
                              color="info", className="mb-3"),
                    
                    html.Div(id='demo-results'),
                    
                    html.Hr(),
                    
                    # Agriculture analysis demo
                    html.H5("3. Agriculture Analysis Demo"),
                    dbc.Row([
                        dbc.Col([
                            dbc.Button("Demo NDVI", id="demo-ndvi-btn", 
                                      color="success", size="sm", className="mb-2"),
                            dbc.Button("Demo NDWI", id="demo-ndwi-btn", 
                                      color="info", size="sm", className="mb-2"),
                            dbc.Button("Demo SAVI", id="demo-savi-btn", 
                                      color="warning", size="sm", className="mb-2"),
                            dbc.Button("Demo EVI", id="demo-evi-btn", 
                                      color="secondary", size="sm", className="mb-2")
                        ])
                    ]),
                    html.Div(id='demo-analysis-results')
                    
                ])
            ])
        ], width=4),
        
        # Right panel - Map and visualization
        dbc.Col([
            dbc.Card([
                dbc.CardHeader("Interactive Map & Visualization"),
                dbc.CardBody([
                    # Map container
                    html.Div(id='map-container', style={'height': '500px'}),
                    
                    html.Hr(),
                    
                    # Demo visualization
                    html.H5("Demo Visualization"),
                    dcc.Graph(id='demo-plot', figure={})
                ])
            ])
        ], width=8)
    ]),
    
    # Hidden divs for storing data
    html.Div(id='uploaded-data-store', style={'display': 'none'}),
    
], fluid=True)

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
            html.H6("✓ Sample data generated successfully!"),
            html.P("Sentinel-2: 6 bands (Blue, Green, Red, NIR, SWIR1, SWIR2)"),
            html.P("Hyperspectral: 50 bands (400nm-1000nm)"),
            html.P("Drone: 3 bands (RGB)")
        ], color="success")
        
    except Exception as e:
        return dbc.Alert(f"Error: {str(e)}", color="danger")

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
            html.H6("✓ Band fusion demo completed!"),
            html.P(f"Fused dataset contains {fusion_result['total_bands']} bands"),
            html.P(f"Sentinel-2 bands: {', '.join(fusion_result['sentinel_bands'])}"),
            html.P(f"Hyperspectral bands: {', '.join(fusion_result['hyperspectral_bands'])}"),
            html.P(f"Fusion method: {fusion_result['fusion_method']}")
        ], color="info")
        
    except Exception as e:
        return dbc.Alert(f"Error: {str(e)}", color="danger")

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
        elif button_id == 'demo-ndwi-btn':
            index_name = "NDWI"
            index_formula = "(Green - NIR) / (Green + NIR)"
            color_scale = 'Blues'
        elif button_id == 'demo-savi-btn':
            index_name = "SAVI"
            index_formula = "((NIR - Red) / (NIR + Red + L)) * (1 + L)"
            color_scale = 'RdYlGn'
        elif button_id == 'demo-evi-btn':
            index_name = "EVI"
            index_formula = "2.5 * ((NIR - Red) / (NIR + 6*Red - 7.5*Blue + 1))"
            color_scale = 'RdYlGn'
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
            title=f"{index_name} Demo Results",
            xaxis_title="X",
            yaxis_title="Y",
            height=300
        )
        
        # Display results
        results = dbc.Card([
            dbc.CardHeader(f"{index_name} Analysis Demo"),
            dbc.CardBody([
                html.P(f"Formula: {index_formula}"),
                dbc.Row([
                    dbc.Col([
                        html.H6("Statistics:"),
                        html.P(f"Min: {stats['min']:.4f}"),
                        html.P(f"Max: {stats['max']:.4f}"),
                        html.P(f"Mean: {stats['mean']:.4f}"),
                        html.P(f"Std: {stats['std']:.4f}")
                    ], width=6),
                    dbc.Col([
                        dcc.Graph(figure=fig)
                    ], width=6)
                ])
            ])
        ])
        
        return results
        
    except Exception as e:
        return dbc.Alert(f"Error: {str(e)}", color="danger")

# Callback for map visualization
@app.callback(
    Output('map-container', 'children'),
    [Input('generate-sample-btn', 'n_clicks')]
)
def update_map_visualization(n_clicks):
    if not n_clicks:
        return html.Div("Click 'Generate Sample Data' to see map visualization", 
                       className="text-center text-muted", 
                       style={'height': '500px', 'lineHeight': '500px'})
    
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
            height=500,
            margin=dict(l=0, r=0, t=40, b=0)
        )
        
        # Center the map
        fig.update_xaxes(range=[115.9, 116.2])
        fig.update_yaxes(range=[38.9, 39.2])
        
        return dcc.Graph(figure=fig, id='map-plot')
        
    except Exception as e:
        return html.Div(f"Error: {str(e)}", className="alert alert-danger")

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
            x=[1, 2, 3, 4],
            y=[0.2, 0.4, 0.6, 0.8],
            mode='lines+markers',
            name='Sample Vegetation Index'
        )).update_layout(
            title="Sample Vegetation Index Trend",
            xaxis_title="Time",
            yaxis_title="Index Value"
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
        line=dict(color='green', width=2)
    )).update_layout(
        title="Vegetation Index Time Series",
        xaxis_title="Time (days)",
        yaxis_title="Index Value",
        height=300
    )

if __name__ == '__main__':
    app.run_server(debug=True, host='0.0.0.0', port=8050)
