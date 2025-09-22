"""
Band fusion utilities for combining Sentinel-2 and Hyperspectral data
"""
import numpy as np
import rasterio
from rasterio.warp import calculate_default_transform, reproject, Resampling
from typing import Dict, List, Tuple, Optional
import logging
import tempfile
import os

logger = logging.getLogger(__name__)

class BandFusion:
    """Class for fusing bands from different datasets"""
    
    def __init__(self):
        self.temp_dir = tempfile.mkdtemp()
    
    def align_datasets(self, sentinel_path: str, hyperspectral_path: str, 
                      target_resolution: float = None) -> Tuple[str, str]:
        """
        Align two datasets to the same spatial reference and resolution
        
        Args:
            sentinel_path: Path to Sentinel-2 file
            hyperspectral_path: Path to hyperspectral file
            target_resolution: Target resolution (uses Sentinel-2 resolution if None)
            
        Returns:
            Tuple of (aligned_sentinel_path, aligned_hyperspectral_path)
        """
        try:
            with rasterio.open(sentinel_path) as sentinel_src:
                # Use Sentinel-2 as reference
                target_crs = sentinel_src.crs
                target_transform = sentinel_src.transform
                target_width = sentinel_src.width
                target_height = sentinel_src.height
                
                if target_resolution:
                    # Calculate new dimensions based on target resolution
                    bounds = sentinel_src.bounds
                    target_width = int((bounds.right - bounds.left) / target_resolution)
                    target_height = int((bounds.top - bounds.bottom) / target_resolution)
                    target_transform = rasterio.transform.from_bounds(
                        bounds.left, bounds.bottom, bounds.right, bounds.top,
                        target_width, target_height
                    )
            
            # Align hyperspectral to Sentinel-2
            aligned_hyperspectral = self._reproject_dataset(
                hyperspectral_path, target_crs, target_transform, 
                target_width, target_height, 'aligned_hyperspectral.tif'
            )
            
            # Align Sentinel-2 if resolution was changed
            if target_resolution:
                aligned_sentinel = self._reproject_dataset(
                    sentinel_path, target_crs, target_transform,
                    target_width, target_height, 'aligned_sentinel.tif'
                )
            else:
                aligned_sentinel = sentinel_path
            
            return aligned_sentinel, aligned_hyperspectral
            
        except Exception as e:
            logger.error(f"Error aligning datasets: {str(e)}")
            return None, None
    
    def _reproject_dataset(self, input_path: str, target_crs, target_transform,
                          target_width: int, target_height: int, 
                          output_name: str) -> str:
        """Reproject dataset to target CRS and resolution"""
        try:
            output_path = os.path.join(self.temp_dir, output_name)
            
            with rasterio.open(input_path) as src:
                with rasterio.open(
                    output_path,
                    'w',
                    driver='GTiff',
                    height=target_height,
                    width=target_width,
                    count=src.count,
                    dtype=src.dtypes[0],
                    crs=target_crs,
                    transform=target_transform,
                    compress='lzw'
                ) as dst:
                    for i in range(1, src.count + 1):
                        reproject(
                            source=rasterio.band(src, i),
                            destination=rasterio.band(dst, i),
                            src_transform=src.transform,
                            src_crs=src.crs,
                            dst_transform=target_transform,
                            dst_crs=target_crs,
                            resampling=Resampling.bilinear
                        )
            
            return output_path
            
        except Exception as e:
            logger.error(f"Error reprojecting dataset: {str(e)}")
            return None
    
    def fuse_bands(self, sentinel_path: str, hyperspectral_path: str,
                  sentinel_bands: List[int], hyperspectral_bands: List[int],
                  fusion_method: str = 'concatenate') -> str:
        """
        Fuse selected bands from Sentinel-2 and Hyperspectral data
        
        Args:
            sentinel_path: Path to aligned Sentinel-2 file
            hyperspectral_path: Path to aligned hyperspectral file
            sentinel_bands: List of Sentinel-2 band indices to fuse
            hyperspectral_bands: List of hyperspectral band indices to fuse
            fusion_method: Method for fusion ('concatenate', 'weighted_average', 'pca')
            
        Returns:
            Path to fused dataset
        """
        try:
            output_path = os.path.join(self.temp_dir, 'fused_dataset.tif')
            
            with rasterio.open(sentinel_path) as sentinel_src:
                with rasterio.open(hyperspectral_path) as hyper_src:
                    # Read selected bands
                    sentinel_data = sentinel_src.read(sentinel_bands)
                    hyper_data = hyper_src.read(hyperspectral_bands)
                    
                    # Apply fusion method
                    if fusion_method == 'concatenate':
                        fused_data = np.concatenate([sentinel_data, hyper_data], axis=0)
                    elif fusion_method == 'weighted_average':
                        # Simple weighted average (equal weights)
                        if len(sentinel_bands) == len(hyperspectral_bands):
                            fused_data = (sentinel_data + hyper_data) / 2
                        else:
                            # Concatenate if different number of bands
                            fused_data = np.concatenate([sentinel_data, hyper_data], axis=0)
                    elif fusion_method == 'pca':
                        # Simple PCA-like fusion (concatenate for now)
                        fused_data = np.concatenate([sentinel_data, hyper_data], axis=0)
                    else:
                        raise ValueError(f"Unknown fusion method: {fusion_method}")
                    
                    # Write fused dataset
                    with rasterio.open(
                        output_path,
                        'w',
                        driver='GTiff',
                        height=sentinel_src.height,
                        width=sentinel_src.width,
                        count=fused_data.shape[0],
                        dtype=fused_data.dtype,
                        crs=sentinel_src.crs,
                        transform=sentinel_src.transform,
                        compress='lzw'
                    ) as dst:
                        for i in range(fused_data.shape[0]):
                            dst.write(fused_data[i], i + 1)
            
            return output_path
            
        except Exception as e:
            logger.error(f"Error fusing bands: {str(e)}")
            return None
    
    def create_fusion_metadata(self, sentinel_bands: List[int], 
                              hyperspectral_bands: List[int],
                              sentinel_band_names: Dict[int, str],
                              hyperspectral_band_names: Dict[int, str]) -> Dict:
        """
        Create metadata for fused dataset
        
        Args:
            sentinel_bands: List of Sentinel-2 band indices
            hyperspectral_bands: List of hyperspectral band indices
            sentinel_band_names: Mapping of Sentinel-2 band indices to names
            hyperspectral_band_names: Mapping of hyperspectral band indices to names
            
        Returns:
            Metadata dictionary
        """
        try:
            metadata = {
                'total_bands': len(sentinel_bands) + len(hyperspectral_bands),
                'sentinel_bands': {
                    'count': len(sentinel_bands),
                    'indices': sentinel_bands,
                    'names': [sentinel_band_names.get(i, f'Sentinel_Band_{i}') for i in sentinel_bands]
                },
                'hyperspectral_bands': {
                    'count': len(hyperspectral_bands),
                    'indices': hyperspectral_bands,
                    'names': [hyperspectral_band_names.get(i, f'Hyper_Band_{i}') for i in hyperspectral_bands]
                },
                'fusion_info': {
                    'sentinel_start_band': 1,
                    'sentinel_end_band': len(sentinel_bands),
                    'hyperspectral_start_band': len(sentinel_bands) + 1,
                    'hyperspectral_end_band': len(sentinel_bands) + len(hyperspectral_bands)
                }
            }
            
            return metadata
            
        except Exception as e:
            logger.error(f"Error creating fusion metadata: {str(e)}")
            return None
    
    def cleanup_temp_files(self):
        """Clean up temporary files"""
        try:
            import shutil
            shutil.rmtree(self.temp_dir, ignore_errors=True)
        except Exception as e:
            logger.error(f"Error cleaning up temp files: {str(e)}")


def validate_band_selection(sentinel_bands: List[int], hyperspectral_bands: List[int],
                          max_bands: int = 50) -> Tuple[bool, str]:
    """
    Validate band selection for fusion
    
    Args:
        sentinel_bands: List of Sentinel-2 band indices
        hyperspectral_bands: List of hyperspectral band indices
        max_bands: Maximum allowed bands
        
    Returns:
        Tuple of (is_valid, error_message)
    """
    try:
        total_bands = len(sentinel_bands) + len(hyperspectral_bands)
        
        if total_bands == 0:
            return False, "No bands selected for fusion"
        
        if total_bands > max_bands:
            return False, f"Too many bands selected ({total_bands}). Maximum allowed: {max_bands}"
        
        if len(sentinel_bands) == 0:
            return False, "At least one Sentinel-2 band must be selected"
        
        if len(hyperspectral_bands) == 0:
            return False, "At least one hyperspectral band must be selected"
        
        return True, "Band selection is valid"
        
    except Exception as e:
        logger.error(f"Error validating band selection: {str(e)}")
        return False, f"Validation error: {str(e)}"


def suggest_optimal_bands(sentinel_band_mapping: Dict[str, int],
                        hyperspectral_band_mapping: Dict[str, int]) -> Dict:
    """
    Suggest optimal bands for fusion based on common agriculture applications
    
    Args:
        sentinel_band_mapping: Sentinel-2 band mapping
        hyperspectral_band_mapping: Hyperspectral band mapping
        
    Returns:
        Dictionary with suggested bands
    """
    try:
        suggestions = {
            'vegetation_analysis': {
                'sentinel_bands': [],
                'hyperspectral_bands': [],
                'description': 'Bands optimal for vegetation analysis'
            },
            'water_analysis': {
                'sentinel_bands': [],
                'hyperspectral_bands': [],
                'description': 'Bands optimal for water analysis'
            },
            'soil_analysis': {
                'sentinel_bands': [],
                'hyperspectral_bands': [],
                'description': 'Bands optimal for soil analysis'
            }
        }
        
        # Suggest Sentinel-2 bands
        if 'Red' in sentinel_band_mapping:
            suggestions['vegetation_analysis']['sentinel_bands'].append(sentinel_band_mapping['Red'])
        if 'NIR' in sentinel_band_mapping:
            suggestions['vegetation_analysis']['sentinel_bands'].append(sentinel_band_mapping['NIR'])
        if 'Green' in sentinel_band_mapping:
            suggestions['water_analysis']['sentinel_bands'].append(sentinel_band_mapping['Green'])
        if 'SWIR 1' in sentinel_band_mapping:
            suggestions['soil_analysis']['sentinel_bands'].append(sentinel_band_mapping['SWIR 1'])
        
        # Suggest hyperspectral bands (select a few representative bands)
        hyper_bands = list(hyperspectral_band_mapping.values())
        if len(hyper_bands) > 0:
            # Select bands at different wavelengths
            selected_indices = [0, len(hyper_bands)//4, len(hyper_bands)//2, 
                              3*len(hyper_bands)//4, len(hyper_bands)-1]
            selected_bands = [hyper_bands[i] for i in selected_indices if i < len(hyper_bands)]
            
            for suggestion in suggestions.values():
                suggestion['hyperspectral_bands'] = selected_bands[:3]  # Limit to 3 bands
        
        return suggestions
        
    except Exception as e:
        logger.error(f"Error suggesting optimal bands: {str(e)}")
        return {}
