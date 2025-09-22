"""
Map visualization utilities for geospatial data
"""
import numpy as np
import rasterio
import plotly.graph_objs as go
import plotly.express as px
from typing import Dict, List, Tuple, Optional
import logging
import base64
import io
from PIL import Image
import tempfile
import os
from dash import html, dcc

logger = logging.getLogger(__name__)

class MapVisualizer:
    """Class for creating map visualizations"""
    
    def __init__(self):
        self.temp_dir = tempfile.mkdtemp()
    
    def create_rgb_composite(self, file_path: str, red_band: int, green_band: int, 
                           blue_band: int, max_size: Tuple[int, int] = (1000, 1000)) -> str:
        """
        Create RGB composite and return as base64 encoded image
        
        Args:
            file_path: Path to raster file
            red_band: Red band index (1-based)
            green_band: Green band index (1-based)
            blue_band: Blue band index (1-based)
            max_size: Maximum size for resampling
            
        Returns:
            Base64 encoded image string
        """
        try:
            with rasterio.open(file_path) as src:
                # Read RGB bands
                rgb_data = src.read([red_band, green_band, blue_band])
                
                # Resample if too large
                if rgb_data.shape[1] > max_size[0] or rgb_data.shape[2] > max_size[1]:
                    scale_factor = min(max_size[0] / rgb_data.shape[1], max_size[1] / rgb_data.shape[2])
                    new_height = int(rgb_data.shape[1] * scale_factor)
                    new_width = int(rgb_data.shape[2] * scale_factor)
                    
                    # Simple resampling
                    rgb_data = np.array([
                        self._resample_band(rgb_data[i], new_height, new_width) 
                        for i in range(3)
                    ])
                
                # Normalize to 0-255 range
                rgb_normalized = np.zeros((rgb_data.shape[1], rgb_data.shape[2], 3), dtype=np.uint8)
                
                for i, band_data in enumerate(rgb_data):
                    # Handle nodata values
                    if src.nodata is not None:
                        band_data = np.where(band_data == src.nodata, np.nan, band_data)
                    
                    # Stretch to 0-255
                    min_val = np.nanmin(band_data)
                    max_val = np.nanmax(band_data)
                    
                    if max_val > min_val:
                        normalized = ((band_data - min_val) / (max_val - min_val) * 255).astype(np.uint8)
                        rgb_normalized[:, :, i] = normalized
                
                # Convert to PIL Image
                img = Image.fromarray(rgb_normalized)
                
                # Convert to base64
                buffer = io.BytesIO()
                img.save(buffer, format='PNG')
                img_str = base64.b64encode(buffer.getvalue()).decode()
                
                return f"data:image/png;base64,{img_str}"
                
        except Exception as e:
            logger.error(f"Error creating RGB composite: {str(e)}")
            return None
    
    def _resample_band(self, band_data: np.ndarray, new_height: int, new_width: int) -> np.ndarray:
        """Simple resampling of a single band"""
        from scipy.ndimage import zoom
        
        zoom_factors = (new_height / band_data.shape[0], new_width / band_data.shape[1])
        return zoom(band_data, zoom_factors, order=1)
    
    def create_single_band_visualization(self, file_path: str, band: int, 
                                       colormap: str = 'viridis') -> str:
        """
        Create single band visualization
        
        Args:
            file_path: Path to raster file
            band: Band index (1-based)
            colormap: Colormap name
            
        Returns:
            Base64 encoded image string
        """
        try:
            with rasterio.open(file_path) as src:
                band_data = src.read(band)
                
                # Resample if too large
                if band_data.shape[0] > 1000 or band_data.shape[1] > 1000:
                    scale_factor = min(1000 / band_data.shape[0], 1000 / band_data.shape[1])
                    new_height = int(band_data.shape[0] * scale_factor)
                    new_width = int(band_data.shape[1] * scale_factor)
                    band_data = self._resample_band(band_data, new_height, new_width)
                
                # Handle nodata values
                if src.nodata is not None:
                    band_data = np.where(band_data == src.nodata, np.nan, band_data)
                
                # Normalize to 0-255 range
                min_val = np.nanmin(band_data)
                max_val = np.nanmax(band_data)
                
                if max_val > min_val:
                    normalized = ((band_data - min_val) / (max_val - min_val) * 255).astype(np.uint8)
                else:
                    normalized = np.zeros_like(band_data, dtype=np.uint8)
                
                # Apply colormap
                colored = self._apply_colormap(normalized, colormap)
                
                # Convert to PIL Image
                img = Image.fromarray(colored)
                
                # Convert to base64
                buffer = io.BytesIO()
                img.save(buffer, format='PNG')
                img_str = base64.b64encode(buffer.getvalue()).decode()
                
                return f"data:image/png;base64,{img_str}"
                
        except Exception as e:
            logger.error(f"Error creating single band visualization: {str(e)}")
            return None
    
    def _apply_colormap(self, data: np.ndarray, colormap: str) -> np.ndarray:
        """Apply colormap to grayscale data"""
        try:
            import matplotlib.pyplot as plt
            import matplotlib.cm as cm
            
            # Get colormap
            cmap = cm.get_cmap(colormap)
            
            # Normalize data to 0-1
            normalized = data.astype(np.float32) / 255.0
            
            # Apply colormap
            colored = cmap(normalized)
            
            # Convert to RGB (remove alpha channel)
            colored_rgb = (colored[:, :, :3] * 255).astype(np.uint8)
            
            return colored_rgb
            
        except Exception as e:
            logger.error(f"Error applying colormap: {str(e)}")
            # Fallback to grayscale
            return np.stack([data, data, data], axis=2)
    
    def create_index_visualization(self, index_data: np.ndarray, index_name: str,
                                 colormap: str = 'RdYlGn') -> str:
        """
        Create visualization for vegetation index
        
        Args:
            index_data: Index data array
            index_name: Name of the index
            colormap: Colormap name
            
        Returns:
            Base64 encoded image string
        """
        try:
            # Resample if too large
            if index_data.shape[0] > 1000 or index_data.shape[1] > 1000:
                scale_factor = min(1000 / index_data.shape[0], 1000 / index_data.shape[1])
                new_height = int(index_data.shape[0] * scale_factor)
                new_width = int(index_data.shape[1] * scale_factor)
                index_data = self._resample_band(index_data, new_height, new_width)
            
            # Normalize to 0-255 range
            min_val = np.nanmin(index_data)
            max_val = np.nanmax(index_data)
            
            if max_val > min_val:
                normalized = ((index_data - min_val) / (max_val - min_val) * 255).astype(np.uint8)
            else:
                normalized = np.zeros_like(index_data, dtype=np.uint8)
            
            # Apply colormap
            colored = self._apply_colormap(normalized, colormap)
            
            # Convert to PIL Image
            img = Image.fromarray(colored)
            
            # Convert to base64
            buffer = io.BytesIO()
            img.save(buffer, format='PNG')
            img_str = base64.b64encode(buffer.getvalue()).decode()
            
            return f"data:image/png;base64,{img_str}"
            
        except Exception as e:
            logger.error(f"Error creating index visualization: {str(e)}")
            return None
    
    def create_plotly_heatmap(self, data: np.ndarray, title: str = "Data Visualization",
                            colormap: str = 'viridis') -> go.Figure:
        """
        Create Plotly heatmap
        
        Args:
            data: Data array
            title: Plot title
            colormap: Colormap name
            
        Returns:
            Plotly figure
        """
        try:
            # Resample if too large
            if data.shape[0] > 500 or data.shape[1] > 500:
                scale_factor = min(500 / data.shape[0], 500 / data.shape[1])
                new_height = int(data.shape[0] * scale_factor)
                new_width = int(data.shape[1] * scale_factor)
                data = self._resample_band(data, new_height, new_width)
            
            fig = go.Figure(data=go.Heatmap(
                z=data,
                colorscale=colormap,
                showscale=True,
                hoverongaps=False
            ))
            
            fig.update_layout(
                title=title,
                xaxis_title="X",
                yaxis_title="Y",
                height=400,
                margin=dict(l=0, r=0, t=40, b=0)
            )
            
            return fig
            
        except Exception as e:
            logger.error(f"Error creating Plotly heatmap: {str(e)}")
            return go.Figure()
    
    def get_raster_bounds(self, file_path: str) -> Dict:
        """
        Get raster bounds and CRS information
        
        Args:
            file_path: Path to raster file
            
        Returns:
            Dictionary with bounds and CRS info
        """
        try:
            with rasterio.open(file_path) as src:
                bounds = src.bounds
                crs = src.crs
                
                return {
                    'bounds': {
                        'left': bounds.left,
                        'bottom': bounds.bottom,
                        'right': bounds.right,
                        'top': bounds.top
                    },
                    'crs': str(crs),
                    'center': {
                        'lat': (bounds.top + bounds.bottom) / 2,
                        'lon': (bounds.left + bounds.right) / 2
                    }
                }
                
        except Exception as e:
            logger.error(f"Error getting raster bounds: {str(e)}")
            return None
    
    def cleanup_temp_files(self):
        """Clean up temporary files"""
        try:
            import shutil
            shutil.rmtree(self.temp_dir, ignore_errors=True)
        except Exception as e:
            logger.error(f"Error cleaning up temp files: {str(e)}")


def create_map_component(bounds: Dict, center: Dict, zoom: int = 10) -> html.Div:
    """
    Create map component for displaying raster data
    
    Args:
        bounds: Raster bounds
        center: Map center coordinates
        zoom: Initial zoom level
        
    Returns:
        Map component
    """
    try:
        # Create map using Plotly
        fig = go.Figure()
        
        # Add bounds rectangle
        fig.add_shape(
            type="rect",
            x0=bounds['left'], y0=bounds['bottom'],
            x1=bounds['right'], y1=bounds['top'],
            line=dict(color="red", width=2),
            fillcolor="rgba(255,0,0,0.1)"
        )
        
        fig.update_layout(
            title="Raster Data Bounds",
            xaxis_title="Longitude",
            yaxis_title="Latitude",
            height=500,
            margin=dict(l=0, r=0, t=40, b=0)
        )
        
        # Center the map
        fig.update_xaxes(range=[bounds['left'] - 0.01, bounds['right'] + 0.01])
        fig.update_yaxes(range=[bounds['bottom'] - 0.01, bounds['top'] + 0.01])
        
        return dcc.Graph(figure=fig, id='map-plot')
        
    except Exception as e:
        logger.error(f"Error creating map component: {str(e)}")
        return html.Div("Error creating map", className="alert alert-danger")
