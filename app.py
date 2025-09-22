"""
Multi-fusion Geospatial Analytics Platform for Agriculture
Main Dash application
"""
import dash
from dash import dcc, html, Input, Output, State, callback_context, dash_table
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
from utils.raster_utils import RasterProcessor, detect_sentinel2_bands, detect_hyperspectral_bands
from utils.agriculture_indices import AgricultureIndices, calculate_all_indices
from utils.band_fusion import BandFusion, validate_band_selection, suggest_optimal_bands
from utils.map_utils import MapVisualizer, create_map_component

# Set up logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Initialize Dash app
app = dash.Dash(__name__, external_stylesheets=[dbc.themes.BOOTSTRAP])
app.title = "Multi-fusion Geospatial Analytics Platform"

# Global variables for storing data
uploaded_files = {
    'sentinel2': None,
    'hyperspectral': None,
    'drone': None
}

raster_processors = {
    'sentinel2': RasterProcessor(),
    'hyperspectral': RasterProcessor(),
    'drone': RasterProcessor()
}

band_fusion = BandFusion()
map_visualizer = MapVisualizer()

# App layout
app.layout = dbc.Container([
    # Header
    dbc.Row([
        dbc.Col([
            html.H1("Multi-fusion Geospatial Analytics Platform", 
                   className="text-center mb-4"),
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
                    
                    # Band management
                    html.H5("2. Band Management"),
                    
                    # Sentinel-2 bands
                    dbc.Card([
                        dbc.CardHeader("Sentinel-2 Bands"),
                        dbc.CardBody([
                            html.Div(id='sentinel2-bands'),
                            html.Div(id='sentinel2-band-selection')
                        ])
                    ], className="mb-3"),
                    
                    # Hyperspectral bands
                    dbc.Card([
                        dbc.CardHeader("Hyperspectral Bands"),
                        dbc.CardBody([
                            html.Div(id='hyperspectral-bands'),
                            html.Div(id='hyperspectral-band-selection')
                        ])
                    ], className="mb-3"),
                    
                    html.Hr(),
                    
                    # Band fusion
                    html.H5("3. Band Fusion"),
                    dbc.Button("Fuse Selected Bands", id="fuse-bands-btn", 
                              color="primary", className="mb-3", disabled=True),
                    html.Div(id='fusion-status'),
                    
                    html.Hr(),
                    
                    # Analysis tools
                    html.H5("4. Agriculture Analysis"),
                    dbc.Row([
                        dbc.Col([
                            dbc.Button("Calculate NDVI", id="calc-ndvi-btn", 
                                      color="success", size="sm", className="mb-2", disabled=True),
                            dbc.Button("Calculate NDWI", id="calc-ndwi-btn", 
                                      color="info", size="sm", className="mb-2", disabled=True),
                            dbc.Button("Calculate SAVI", id="calc-savi-btn", 
                                      color="warning", size="sm", className="mb-2", disabled=True),
                            dbc.Button("Calculate EVI", id="calc-evi-btn", 
                                      color="secondary", size="sm", className="mb-2", disabled=True)
                        ])
                    ]),
                    html.Div(id='analysis-results')
                    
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
                    
                    # Visualization controls
                    html.H5("Visualization Controls"),
                    dbc.Row([
                        dbc.Col([
                            html.Label("Dataset:"),
                            dcc.Dropdown(
                                id='dataset-dropdown',
                                options=[
                                    {'label': 'Sentinel-2', 'value': 'sentinel2'},
                                    {'label': 'Hyperspectral', 'value': 'hyperspectral'},
                                    {'label': 'Drone', 'value': 'drone'},
                                    {'label': 'Fused Data', 'value': 'fused'}
                                ],
                                value='sentinel2',
                                disabled=True
                            )
                        ], width=6),
                        dbc.Col([
                            html.Label("Visualization Mode:"),
                            dcc.Dropdown(
                                id='viz-mode-dropdown',
                                options=[
                                    {'label': 'RGB Composite', 'value': 'rgb'},
                                    {'label': 'Single Band', 'value': 'single'},
                                    {'label': 'Index Map', 'value': 'index'}
                                ],
                                value='rgb',
                                disabled=True
                            )
                        ], width=6)
                    ], className="mb-3"),
                    
                    # Band selection for visualization
                    html.Div(id='viz-band-selection'),
                    
                    # Results display
                    html.Div(id='results-display')
                ])
            ])
        ], width=8)
    ]),
    
    # Hidden divs for storing data
    html.Div(id='uploaded-data-store', style={'display': 'none'}),
    html.Div(id='band-data-store', style={'display': 'none'}),
    html.Div(id='analysis-data-store', style={'display': 'none'})
    
], fluid=True)

# Callback for file uploads
@app.callback(
    [Output('sentinel2-status', 'children'),
     Output('uploaded-data-store', 'children')],
    [Input('upload-sentinel2', 'contents')],
    [State('upload-sentinel2', 'filename')]
)
def handle_sentinel2_upload(contents, filename):
    if contents is None:
        return "", ""
    
    try:
        # Decode the uploaded file
        content_type, content_string = contents.split(',')
        decoded = base64.b64decode(content_string)
        
        # Save to temporary file
        temp_file = tempfile.NamedTemporaryFile(delete=False, suffix='.tif')
        temp_file.write(decoded)
        temp_file.close()
        
        # Process the raster file
        processor = raster_processors['sentinel2']
        raster_info = processor.read_raster_info(temp_file.name)
        
        if raster_info:
            uploaded_files['sentinel2'] = temp_file.name
            
            # Detect bands
            band_mapping = detect_sentinel2_bands(temp_file.name)
            
            status = dbc.Alert([
                html.H6(f"✓ {filename} uploaded successfully"),
                html.P(f"Dimensions: {raster_info['width']} x {raster_info['height']}"),
                html.P(f"Bands: {raster_info['count']}"),
                html.P(f"CRS: {raster_info['crs']}")
            ], color="success")
            
            # Store data
            data_store = json.dumps({
                'file_path': temp_file.name,
                'raster_info': raster_info,
                'band_mapping': band_mapping
            })
            
            return status, data_store
        else:
            return dbc.Alert("Error processing Sentinel-2 file", color="danger"), ""
            
    except Exception as e:
        logger.error(f"Error uploading Sentinel-2 file: {str(e)}")
        return dbc.Alert(f"Error: {str(e)}", color="danger"), ""

@app.callback(
    [Output('hyperspectral-status', 'children'),
     Output('uploaded-data-store', 'children', allow_duplicate=True)],
    [Input('upload-hyperspectral', 'contents')],
    [State('upload-hyperspectral', 'filename')],
    prevent_initial_call=True
)
def handle_hyperspectral_upload(contents, filename):
    if contents is None:
        return "", ""
    
    try:
        # Decode the uploaded file
        content_type, content_string = contents.split(',')
        decoded = base64.b64decode(content_string)
        
        # Save to temporary file
        temp_file = tempfile.NamedTemporaryFile(delete=False, suffix='.tif')
        temp_file.write(decoded)
        temp_file.close()
        
        # Process the raster file
        processor = raster_processors['hyperspectral']
        raster_info = processor.read_raster_info(temp_file.name)
        
        if raster_info:
            uploaded_files['hyperspectral'] = temp_file.name
            
            # Detect bands
            band_mapping = detect_hyperspectral_bands(temp_file.name)
            
            status = dbc.Alert([
                html.H6(f"✓ {filename} uploaded successfully"),
                html.P(f"Dimensions: {raster_info['width']} x {raster_info['height']}"),
                html.P(f"Bands: {raster_info['count']}"),
                html.P(f"CRS: {raster_info['crs']}")
            ], color="success")
            
            # Store data
            data_store = json.dumps({
                'file_path': temp_file.name,
                'raster_info': raster_info,
                'band_mapping': band_mapping
            })
            
            return status, data_store
        else:
            return dbc.Alert("Error processing Hyperspectral file", color="danger"), ""
            
    except Exception as e:
        logger.error(f"Error uploading Hyperspectral file: {str(e)}")
        return dbc.Alert(f"Error: {str(e)}", color="danger"), ""

@app.callback(
    [Output('drone-status', 'children'),
     Output('uploaded-data-store', 'children', allow_duplicate=True)],
    [Input('upload-drone', 'contents')],
    [State('upload-drone', 'filename')],
    prevent_initial_call=True
)
def handle_drone_upload(contents, filename):
    if contents is None:
        return "", ""
    
    try:
        # Decode the uploaded file
        content_type, content_string = contents.split(',')
        decoded = base64.b64decode(content_string)
        
        # Save to temporary file
        temp_file = tempfile.NamedTemporaryFile(delete=False, suffix='.tif')
        temp_file.write(decoded)
        temp_file.close()
        
        # Process the raster file
        processor = raster_processors['drone']
        raster_info = processor.read_raster_info(temp_file.name)
        
        if raster_info:
            uploaded_files['drone'] = temp_file.name
            
            status = dbc.Alert([
                html.H6(f"✓ {filename} uploaded successfully"),
                html.P(f"Dimensions: {raster_info['width']} x {raster_info['height']}"),
                html.P(f"Bands: {raster_info['count']}"),
                html.P(f"CRS: {raster_info['crs']}")
            ], color="success")
            
            # Store data
            data_store = json.dumps({
                'file_path': temp_file.name,
                'raster_info': raster_info,
                'band_mapping': {}
            })
            
            return status, data_store
        else:
            return dbc.Alert("Error processing Drone file", color="danger"), ""
            
    except Exception as e:
        logger.error(f"Error uploading Drone file: {str(e)}")
        return dbc.Alert(f"Error: {str(e)}", color="danger"), ""

# Callback for band management
@app.callback(
    [Output('sentinel2-bands', 'children'),
     Output('sentinel2-band-selection', 'children')],
    [Input('uploaded-data-store', 'children')]
)
def update_sentinel2_bands(data_store):
    if not data_store:
        return "", ""
    
    try:
        data = json.loads(data_store)
        if 'band_mapping' not in data:
            return "", ""
        
        band_mapping = data['band_mapping']
        
        # Display available bands
        bands_info = []
        for band_name, band_idx in band_mapping.items():
            bands_info.append(
                dbc.Badge(f"{band_name} (Band {band_idx})", color="primary", className="me-1 mb-1")
            )
        
        bands_display = html.Div(bands_info)
        
        # Band selection dropdowns
        band_options = [{'label': f"{name} (Band {idx})", 'value': idx} 
                       for name, idx in band_mapping.items()]
        
        band_selection = dbc.Row([
            dbc.Col([
                html.Label("Select Bands for Fusion:"),
                dcc.Dropdown(
                    id='sentinel2-band-dropdown',
                    options=band_options,
                    multi=True,
                    placeholder="Select Sentinel-2 bands..."
                )
            ])
        ])
        
        return bands_display, band_selection
        
    except Exception as e:
        logger.error(f"Error updating Sentinel-2 bands: {str(e)}")
        return "", ""

@app.callback(
    [Output('hyperspectral-bands', 'children'),
     Output('hyperspectral-band-selection', 'children')],
    [Input('uploaded-data-store', 'children')]
)
def update_hyperspectral_bands(data_store):
    if not data_store:
        return "", ""
    
    try:
        data = json.loads(data_store)
        if 'band_mapping' not in data:
            return "", ""
        
        band_mapping = data['band_mapping']
        
        # Display available bands (limit to first 20 for display)
        bands_info = []
        display_bands = list(band_mapping.items())[:20]
        
        for band_name, band_idx in display_bands:
            bands_info.append(
                dbc.Badge(f"{band_name} (Band {band_idx})", color="info", className="me-1 mb-1")
            )
        
        if len(band_mapping) > 20:
            bands_info.append(
                dbc.Badge(f"... and {len(band_mapping) - 20} more bands", color="secondary", className="me-1 mb-1")
            )
        
        bands_display = html.Div(bands_info)
        
        # Band selection dropdowns
        band_options = [{'label': f"{name} (Band {idx})", 'value': idx} 
                       for name, idx in band_mapping.items()]
        
        band_selection = dbc.Row([
            dbc.Col([
                html.Label("Select Bands for Fusion:"),
                dcc.Dropdown(
                    id='hyperspectral-band-dropdown',
                    options=band_options,
                    multi=True,
                    placeholder="Select Hyperspectral bands..."
                )
            ])
        ])
        
        return bands_display, band_selection
        
    except Exception as e:
        logger.error(f"Error updating Hyperspectral bands: {str(e)}")
        return "", ""

# Callback for band fusion
@app.callback(
    [Output('fusion-status', 'children'),
     Output('fuse-bands-btn', 'disabled')],
    [Input('sentinel2-band-dropdown', 'value'),
     Input('hyperspectral-band-dropdown', 'value')]
)
def update_fusion_button(sentinel_bands, hyperspectral_bands):
    if not sentinel_bands or not hyperspectral_bands:
        return "", True
    
    # Validate band selection
    is_valid, error_msg = validate_band_selection(sentinel_bands, hyperspectral_bands)
    
    if is_valid:
        return dbc.Alert(f"Ready to fuse {len(sentinel_bands)} Sentinel-2 bands with {len(hyperspectral_bands)} Hyperspectral bands", 
                        color="info"), False
    else:
        return dbc.Alert(error_msg, color="warning"), True

# Callback for agriculture analysis
@app.callback(
    Output('analysis-results', 'children'),
    [Input('calc-ndvi-btn', 'n_clicks'),
     Input('calc-ndwi-btn', 'n_clicks'),
     Input('calc-savi-btn', 'n_clicks'),
     Input('calc-evi-btn', 'n_clicks')],
    [State('uploaded-data-store', 'children')]
)
def calculate_agriculture_indices(ndvi_clicks, ndwi_clicks, savi_clicks, evi_clicks, data_store):
    ctx = callback_context
    if not ctx.triggered or not data_store:
        return ""
    
    button_id = ctx.triggered[0]['prop_id'].split('.')[0]
    
    try:
        data = json.loads(data_store)
        file_path = data['file_path']
        band_mapping = data['band_mapping']
        
        # Read raster data
        processor = RasterProcessor()
        raster_info = processor.read_raster_info(file_path)
        
        if not raster_info:
            return dbc.Alert("Error reading raster file", color="danger")
        
        # Calculate the requested index
        if button_id == 'calc-ndvi-btn':
            if 'NIR' in band_mapping and 'Red' in band_mapping:
                nir_data = processor.read_bands(file_path, [band_mapping['NIR']])[0][0]
                red_data = processor.read_bands(file_path, [band_mapping['Red']])[0][0]
                index_data = AgricultureIndices.calculate_ndvi(nir_data, red_data, raster_info['nodata'])
                index_name = "NDVI"
            else:
                return dbc.Alert("NIR and Red bands required for NDVI calculation", color="warning")
        
        elif button_id == 'calc-ndwi-btn':
            if 'Green' in band_mapping and 'NIR' in band_mapping:
                green_data = processor.read_bands(file_path, [band_mapping['Green']])[0][0]
                nir_data = processor.read_bands(file_path, [band_mapping['NIR']])[0][0]
                index_data = AgricultureIndices.calculate_ndwi(green_data, nir_data, raster_info['nodata'])
                index_name = "NDWI"
            else:
                return dbc.Alert("Green and NIR bands required for NDWI calculation", color="warning")
        
        elif button_id == 'calc-savi-btn':
            if 'NIR' in band_mapping and 'Red' in band_mapping:
                nir_data = processor.read_bands(file_path, [band_mapping['NIR']])[0][0]
                red_data = processor.read_bands(file_path, [band_mapping['Red']])[0][0]
                index_data = AgricultureIndices.calculate_savi(nir_data, red_data, nodata=raster_info['nodata'])
                index_name = "SAVI"
            else:
                return dbc.Alert("NIR and Red bands required for SAVI calculation", color="warning")
        
        elif button_id == 'calc-evi-btn':
            if 'NIR' in band_mapping and 'Red' in band_mapping and 'Blue' in band_mapping:
                nir_data = processor.read_bands(file_path, [band_mapping['NIR']])[0][0]
                red_data = processor.read_bands(file_path, [band_mapping['Red']])[0][0]
                blue_data = processor.read_bands(file_path, [band_mapping['Blue']])[0][0]
                index_data = AgricultureIndices.calculate_evi(nir_data, red_data, blue_data, raster_info['nodata'])
                index_name = "EVI"
            else:
                return dbc.Alert("NIR, Red, and Blue bands required for EVI calculation", color="warning")
        
        else:
            return ""
        
        if index_data is not None:
            # Calculate statistics
            stats = AgricultureIndices.get_index_statistics(index_data)
            
            # Create visualization
            fig = go.Figure(data=go.Heatmap(
                z=index_data,
                colorscale='RdYlGn',
                showscale=True
            ))
            
            fig.update_layout(
                title=f"{index_name} Map",
                xaxis_title="X",
                yaxis_title="Y",
                height=400
            )
            
            # Display results
            results = dbc.Card([
                dbc.CardHeader(f"{index_name} Analysis Results"),
                dbc.CardBody([
                    dbc.Row([
                        dbc.Col([
                            html.H6("Statistics:"),
                            html.P(f"Min: {stats['min']:.4f}"),
                            html.P(f"Max: {stats['max']:.4f}"),
                            html.P(f"Mean: {stats['mean']:.4f}"),
                            html.P(f"Std: {stats['std']:.4f}")
                        ], width=6),
                        dbc.Col([
                            html.H6("Pixel Count:"),
                            html.P(f"Valid: {stats['valid_pixels']:,}"),
                            html.P(f"Total: {stats['total_pixels']:,}")
                        ], width=6)
                    ]),
                    dcc.Graph(figure=fig)
                ])
            ])
            
            return results
        else:
            return dbc.Alert(f"Error calculating {index_name}", color="danger")
            
    except Exception as e:
        logger.error(f"Error in agriculture analysis: {str(e)}")
        return dbc.Alert(f"Error: {str(e)}", color="danger")

# Callback for enabling/disabling analysis buttons
@app.callback(
    [Output('calc-ndvi-btn', 'disabled'),
     Output('calc-ndwi-btn', 'disabled'),
     Output('calc-savi-btn', 'disabled'),
     Output('calc-evi-btn', 'disabled')],
    [Input('uploaded-data-store', 'children')]
)
def update_analysis_buttons(data_store):
    if not data_store:
        return True, True, True, True
    
    try:
        data = json.loads(data_store)
        band_mapping = data.get('band_mapping', {})
        
        # Check which indices can be calculated
        has_nir_red = 'NIR' in band_mapping and 'Red' in band_mapping
        has_green_nir = 'Green' in band_mapping and 'NIR' in band_mapping
        has_blue = 'Blue' in band_mapping
        
        return (
            not has_nir_red,  # NDVI
            not has_green_nir,  # NDWI
            not has_nir_red,  # SAVI
            not (has_nir_red and has_blue)  # EVI
        )
        
    except Exception as e:
        logger.error(f"Error updating analysis buttons: {str(e)}")
        return True, True, True, True

# Callback for map visualization
@app.callback(
    Output('map-container', 'children'),
    [Input('uploaded-data-store', 'children'),
     Input('dataset-dropdown', 'value'),
     Input('viz-mode-dropdown', 'value')],
    [State('viz-band-selection', 'children')]
)
def update_map_visualization(data_store, dataset, viz_mode, band_selection):
    if not data_store:
        return html.Div("Upload data to see map visualization", 
                       className="text-center text-muted", 
                       style={'height': '500px', 'lineHeight': '500px'})
    
    try:
        data = json.loads(data_store)
        file_path = data['file_path']
        band_mapping = data.get('band_mapping', {})
        
        # Get raster bounds
        bounds_info = map_visualizer.get_raster_bounds(file_path)
        if not bounds_info:
            return html.Div("Error reading raster bounds", className="alert alert-danger")
        
        # Create map component
        map_component = create_map_component(bounds_info['bounds'], bounds_info['center'])
        
        return map_component
        
    except Exception as e:
        logger.error(f"Error updating map visualization: {str(e)}")
        return html.Div(f"Error: {str(e)}", className="alert alert-danger")

# Callback for band fusion execution
@app.callback(
    Output('fusion-status', 'children', allow_duplicate=True),
    [Input('fuse-bands-btn', 'n_clicks')],
    [State('sentinel2-band-dropdown', 'value'),
     State('hyperspectral-band-dropdown', 'value'),
     State('uploaded-data-store', 'children')],
    prevent_initial_call=True
)
def execute_band_fusion(n_clicks, sentinel_bands, hyperspectral_bands, data_store):
    if not n_clicks or not data_store:
        return ""
    
    try:
        data = json.loads(data_store)
        
        # Get file paths (assuming both files are uploaded)
        sentinel_path = uploaded_files.get('sentinel2')
        hyperspectral_path = uploaded_files.get('hyperspectral')
        
        if not sentinel_path or not hyperspectral_path:
            return dbc.Alert("Both Sentinel-2 and Hyperspectral files must be uploaded", 
                           color="warning")
        
        # Align datasets
        aligned_sentinel, aligned_hyperspectral = band_fusion.align_datasets(
            sentinel_path, hyperspectral_path
        )
        
        if not aligned_sentinel or not aligned_hyperspectral:
            return dbc.Alert("Error aligning datasets", color="danger")
        
        # Fuse bands
        fused_path = band_fusion.fuse_bands(
            aligned_sentinel, aligned_hyperspectral,
            sentinel_bands, hyperspectral_bands
        )
        
        if fused_path:
            # Create fusion metadata
            sentinel_band_names = {idx: name for name, idx in detect_sentinel2_bands(sentinel_path).items()}
            hyper_band_names = {idx: name for name, idx in detect_hyperspectral_bands(hyperspectral_path).items()}
            
            fusion_metadata = band_fusion.create_fusion_metadata(
                sentinel_bands, hyperspectral_bands,
                sentinel_band_names, hyper_band_names
            )
            
            # Store fused data
            uploaded_files['fused'] = fused_path
            
            return dbc.Alert([
                html.H6("✓ Band fusion completed successfully!"),
                html.P(f"Fused dataset contains {fusion_metadata['total_bands']} bands"),
                html.P(f"Sentinel-2 bands: {fusion_metadata['sentinel_bands']['count']}"),
                html.P(f"Hyperspectral bands: {fusion_metadata['hyperspectral_bands']['count']}")
            ], color="success")
        else:
            return dbc.Alert("Error during band fusion", color="danger")
            
    except Exception as e:
        logger.error(f"Error executing band fusion: {str(e)}")
        return dbc.Alert(f"Error: {str(e)}", color="danger")

# Callback for visualization band selection
@app.callback(
    Output('viz-band-selection', 'children'),
    [Input('dataset-dropdown', 'value'),
     Input('viz-mode-dropdown', 'value')],
    [State('uploaded-data-store', 'children')]
)
def update_visualization_controls(dataset, viz_mode, data_store):
    if not data_store or not dataset:
        return ""
    
    try:
        data = json.loads(data_store)
        band_mapping = data.get('band_mapping', {})
        
        if viz_mode == 'rgb':
            # RGB composite controls
            band_options = [{'label': f"{name} (Band {idx})", 'value': idx} 
                           for name, idx in band_mapping.items()]
            
            return dbc.Row([
                dbc.Col([
                    html.Label("Red Band:"),
                    dcc.Dropdown(
                        id='red-band-dropdown',
                        options=band_options,
                        placeholder="Select red band..."
                    )
                ], width=4),
                dbc.Col([
                    html.Label("Green Band:"),
                    dcc.Dropdown(
                        id='green-band-dropdown',
                        options=band_options,
                        placeholder="Select green band..."
                    )
                ], width=4),
                dbc.Col([
                    html.Label("Blue Band:"),
                    dcc.Dropdown(
                        id='blue-band-dropdown',
                        options=band_options,
                        placeholder="Select blue band..."
                    )
                ], width=4)
            ])
        
        elif viz_mode == 'single':
            # Single band controls
            band_options = [{'label': f"{name} (Band {idx})", 'value': idx} 
                           for name, idx in band_mapping.items()]
            
            return dbc.Row([
                dbc.Col([
                    html.Label("Band:"),
                    dcc.Dropdown(
                        id='single-band-dropdown',
                        options=band_options,
                        placeholder="Select band..."
                    )
                ], width=6),
                dbc.Col([
                    html.Label("Colormap:"),
                    dcc.Dropdown(
                        id='colormap-dropdown',
                        options=[
                            {'label': 'Viridis', 'value': 'viridis'},
                            {'label': 'Plasma', 'value': 'plasma'},
                            {'label': 'Inferno', 'value': 'inferno'},
                            {'label': 'Magma', 'value': 'magma'},
                            {'label': 'Jet', 'value': 'jet'}
                        ],
                        value='viridis'
                    )
                ], width=6)
            ])
        
        else:
            return ""
            
    except Exception as e:
        logger.error(f"Error updating visualization controls: {str(e)}")
        return ""

# Callback for results display
@app.callback(
    Output('results-display', 'children'),
    [Input('red-band-dropdown', 'value'),
     Input('green-band-dropdown', 'value'),
     Input('blue-band-dropdown', 'value'),
     Input('single-band-dropdown', 'value'),
     Input('colormap-dropdown', 'value')],
    [State('dataset-dropdown', 'value'),
     State('viz-mode-dropdown', 'value'),
     State('uploaded-data-store', 'children')]
)
def update_results_display(red_band, green_band, blue_band, single_band, colormap,
                          dataset, viz_mode, data_store):
    if not data_store or not dataset:
        return ""
    
    try:
        data = json.loads(data_store)
        file_path = data['file_path']
        
        if viz_mode == 'rgb' and red_band and green_band and blue_band:
            # Create RGB composite
            rgb_image = map_visualizer.create_rgb_composite(file_path, red_band, green_band, blue_band)
            
            if rgb_image:
                return html.Div([
                    html.H6("RGB Composite"),
                    html.Img(src=rgb_image, style={'width': '100%', 'height': 'auto'})
                ])
        
        elif viz_mode == 'single' and single_band:
            # Create single band visualization
            single_image = map_visualizer.create_single_band_visualization(
                file_path, single_band, colormap or 'viridis'
            )
            
            if single_image:
                return html.Div([
                    html.H6(f"Band {single_band} Visualization"),
                    html.Img(src=single_image, style={'width': '100%', 'height': 'auto'})
                ])
        
        return ""
        
    except Exception as e:
        logger.error(f"Error updating results display: {str(e)}")
        return html.Div(f"Error: {str(e)}", className="alert alert-danger")

if __name__ == '__main__':
    app.run_server(debug=True, host='0.0.0.0', port=8050)
