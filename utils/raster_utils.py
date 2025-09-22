"""
Utility functions for raster data processing and analysis
"""
import rasterio
import numpy as np
from rasterio.warp import calculate_default_transform, reproject, Resampling
from rasterio.mask import mask
import os
import tempfile
from typing import Dict, List, Tuple, Optional
import logging

# Set up logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class RasterProcessor:
    """Class for handling raster data operations"""
    
    def __init__(self):
        self.temp_dir = tempfile.mkdtemp()
    
    def read_raster_info(self, file_path: str) -> Dict:
        """
        Read raster file and extract metadata information
        
        Args:
            file_path: Path to the raster file
            
        Returns:
            Dictionary containing raster metadata
        """
        try:
            with rasterio.open(file_path) as src:
                info = {
                    'file_path': file_path,
                    'filename': os.path.basename(file_path),
                    'width': src.width,
                    'height': src.height,
                    'count': src.count,
                    'crs': str(src.crs),
                    'bounds': src.bounds,
                    'transform': src.transform,
                    'dtype': str(src.dtypes[0]),
                    'nodata': src.nodata,
                    'bands': []
                }
                
                # Get band information
                for i in range(1, src.count + 1):
                    band_info = {
                        'band': i,
                        'name': f'Band_{i}',
                        'dtype': str(src.dtypes[i-1]),
                        'nodata': src.nodata
                    }
                    info['bands'].append(band_info)
                
                return info
                
        except Exception as e:
            logger.error(f"Error reading raster file {file_path}: {str(e)}")
            return None
    
    def read_bands(self, file_path: str, bands: List[int] = None) -> Tuple[np.ndarray, Dict]:
        """
        Read specific bands from raster file
        
        Args:
            file_path: Path to the raster file
            bands: List of band indices to read (1-based)
            
        Returns:
            Tuple of (data_array, metadata)
        """
        try:
            with rasterio.open(file_path) as src:
                if bands is None:
                    bands = list(range(1, src.count + 1))
                
                # Read bands
                data = src.read(bands)
                
                # Get metadata
                meta = src.meta.copy()
                meta.update({
                    'count': len(bands),
                    'dtype': data.dtype
                })
                
                return data, meta
                
        except Exception as e:
            logger.error(f"Error reading bands from {file_path}: {str(e)}")
            return None, None
    
    def get_band_statistics(self, file_path: str, band: int) -> Dict:
        """
        Calculate statistics for a specific band
        
        Args:
            file_path: Path to the raster file
            band: Band index (1-based)
            
        Returns:
            Dictionary with band statistics
        """
        try:
            with rasterio.open(file_path) as src:
                data = src.read(band)
                
                # Mask nodata values
                if src.nodata is not None:
                    data = np.where(data == src.nodata, np.nan, data)
                
                stats = {
                    'min': float(np.nanmin(data)),
                    'max': float(np.nanmax(data)),
                    'mean': float(np.nanmean(data)),
                    'std': float(np.nanstd(data)),
                    'percentile_25': float(np.nanpercentile(data, 25)),
                    'percentile_50': float(np.nanpercentile(data, 50)),
                    'percentile_75': float(np.nanpercentile(data, 75))
                }
                
                return stats
                
        except Exception as e:
            logger.error(f"Error calculating statistics for band {band}: {str(e)}")
            return None
    
    def resample_raster(self, file_path: str, target_resolution: float = None, 
                       target_size: Tuple[int, int] = None) -> str:
        """
        Resample raster to target resolution or size
        
        Args:
            file_path: Path to the raster file
            target_resolution: Target resolution in CRS units
            target_size: Target size as (width, height)
            
        Returns:
            Path to resampled raster file
        """
        try:
            with rasterio.open(file_path) as src:
                if target_size:
                    # Resample to target size
                    transform = rasterio.transform.from_bounds(
                        *src.bounds, target_size[0], target_size[1]
                    )
                elif target_resolution:
                    # Resample to target resolution
                    transform = rasterio.transform.from_bounds(
                        *src.bounds, 
                        int((src.bounds.right - src.bounds.left) / target_resolution),
                        int((src.bounds.top - src.bounds.bottom) / target_resolution)
                    )
                else:
                    # Default resampling to reduce file size
                    scale_factor = 0.5
                    width = int(src.width * scale_factor)
                    height = int(src.height * scale_factor)
                    transform = rasterio.transform.from_bounds(
                        *src.bounds, width, height
                    )
                
                # Create output file
                output_path = os.path.join(self.temp_dir, f"resampled_{os.path.basename(file_path)}")
                
                with rasterio.open(
                    output_path,
                    'w',
                    driver='GTiff',
                    height=transform.height,
                    width=transform.width,
                    count=src.count,
                    dtype=src.dtypes[0],
                    crs=src.crs,
                    transform=transform,
                    compress='lzw'
                ) as dst:
                    for i in range(1, src.count + 1):
                        reproject(
                            source=rasterio.band(src, i),
                            destination=rasterio.band(dst, i),
                            src_transform=src.transform,
                            src_crs=src.crs,
                            dst_transform=transform,
                            dst_crs=src.crs,
                            resampling=Resampling.bilinear
                        )
                
                return output_path
                
        except Exception as e:
            logger.error(f"Error resampling raster: {str(e)}")
            return None
    
    def create_rgb_composite(self, file_path: str, red_band: int, green_band: int, 
                           blue_band: int) -> np.ndarray:
        """
        Create RGB composite from specified bands
        
        Args:
            file_path: Path to the raster file
            red_band: Red band index (1-based)
            green_band: Green band index (1-based)
            blue_band: Blue band index (1-based)
            
        Returns:
            RGB composite array
        """
        try:
            with rasterio.open(file_path) as src:
                # Read RGB bands
                rgb_data = src.read([red_band, green_band, blue_band])
                
                # Normalize to 0-255 range
                rgb_normalized = np.zeros_like(rgb_data, dtype=np.uint8)
                
                for i in range(3):
                    band_data = rgb_data[i]
                    if src.nodata is not None:
                        band_data = np.where(band_data == src.nodata, np.nan, band_data)
                    
                    # Stretch to 0-255
                    min_val = np.nanmin(band_data)
                    max_val = np.nanmax(band_data)
                    
                    if max_val > min_val:
                        rgb_normalized[i] = ((band_data - min_val) / (max_val - min_val) * 255).astype(np.uint8)
                
                return rgb_normalized
                
        except Exception as e:
            logger.error(f"Error creating RGB composite: {str(e)}")
            return None
    
    def cleanup_temp_files(self):
        """Clean up temporary files"""
        try:
            import shutil
            shutil.rmtree(self.temp_dir, ignore_errors=True)
        except Exception as e:
            logger.error(f"Error cleaning up temp files: {str(e)}")


def detect_sentinel2_bands(file_path: str) -> Dict[str, int]:
    """
    Detect Sentinel-2 band mapping based on file structure
    
    Args:
        file_path: Path to Sentinel-2 file
        
    Returns:
        Dictionary mapping band names to indices
    """
    try:
        with rasterio.open(file_path) as src:
            band_count = src.count
            
            # Common Sentinel-2 band mapping
            if band_count >= 13:
                return {
                    'Coastal': 1,
                    'Blue': 2,
                    'Green': 3,
                    'Red': 4,
                    'Red Edge 1': 5,
                    'Red Edge 2': 6,
                    'Red Edge 3': 7,
                    'NIR': 8,
                    'Red Edge 4': 9,
                    'Water Vapor': 10,
                    'SWIR 1': 11,
                    'SWIR 2': 12,
                    'Cirrus': 13
                }
            elif band_count >= 4:
                return {
                    'Blue': 1,
                    'Green': 2,
                    'Red': 3,
                    'NIR': 4
                }
            else:
                # Generic band naming
                return {f'Band_{i}': i for i in range(1, band_count + 1)}
                
    except Exception as e:
        logger.error(f"Error detecting Sentinel-2 bands: {str(e)}")
        return {f'Band_{i}': i for i in range(1, 5)}


def detect_hyperspectral_bands(file_path: str) -> Dict[str, int]:
    """
    Detect hyperspectral band mapping
    
    Args:
        file_path: Path to hyperspectral file
        
    Returns:
        Dictionary mapping band names to indices
    """
    try:
        with rasterio.open(file_path) as src:
            band_count = src.count
            
            # For hyperspectral data, we'll use generic naming
            # In a real application, you might want to read wavelength info from metadata
            if band_count > 100:
                # High spectral resolution
                bands = {}
                for i in range(1, min(band_count + 1, 201)):  # Limit to 200 bands for performance
                    wavelength = 400 + (i - 1) * 2  # Approximate wavelength in nm
                    bands[f'{wavelength}nm'] = i
                return bands
            else:
                # Lower spectral resolution
                return {f'Band_{i}': i for i in range(1, band_count + 1)}
                
    except Exception as e:
        logger.error(f"Error detecting hyperspectral bands: {str(e)}")
        return {f'Band_{i}': i for i in range(1, 5)}
