"""
Agriculture-specific vegetation indices calculations
"""
import numpy as np
import rasterio
from typing import Dict, Tuple, Optional
import logging

logger = logging.getLogger(__name__)

class AgricultureIndices:
    """Class for calculating agriculture-related vegetation indices"""
    
    @staticmethod
    def calculate_ndvi(nir_band: np.ndarray, red_band: np.ndarray, 
                      nodata: Optional[float] = None) -> np.ndarray:
        """
        Calculate Normalized Difference Vegetation Index (NDVI)
        NDVI = (NIR - Red) / (NIR + Red)
        
        Args:
            nir_band: Near-infrared band data
            red_band: Red band data
            nodata: No data value
            
        Returns:
            NDVI array
        """
        try:
            # Handle nodata values
            if nodata is not None:
                nir_band = np.where(nir_band == nodata, np.nan, nir_band)
                red_band = np.where(red_band == nodata, np.nan, red_band)
            
            # Avoid division by zero
            denominator = nir_band + red_band
            denominator = np.where(denominator == 0, np.nan, denominator)
            
            ndvi = (nir_band - red_band) / denominator
            
            # Clip values to valid range [-1, 1]
            ndvi = np.clip(ndvi, -1, 1)
            
            return ndvi
            
        except Exception as e:
            logger.error(f"Error calculating NDVI: {str(e)}")
            return None
    
    @staticmethod
    def calculate_ndwi(green_band: np.ndarray, nir_band: np.ndarray,
                      nodata: Optional[float] = None) -> np.ndarray:
        """
        Calculate Normalized Difference Water Index (NDWI)
        NDWI = (Green - NIR) / (Green + NIR)
        
        Args:
            green_band: Green band data
            nir_band: Near-infrared band data
            nodata: No data value
            
        Returns:
            NDWI array
        """
        try:
            # Handle nodata values
            if nodata is not None:
                green_band = np.where(green_band == nodata, np.nan, green_band)
                nir_band = np.where(nir_band == nodata, np.nan, nir_band)
            
            # Avoid division by zero
            denominator = green_band + nir_band
            denominator = np.where(denominator == 0, np.nan, denominator)
            
            ndwi = (green_band - nir_band) / denominator
            
            # Clip values to valid range [-1, 1]
            ndwi = np.clip(ndwi, -1, 1)
            
            return ndwi
            
        except Exception as e:
            logger.error(f"Error calculating NDWI: {str(e)}")
            return None
    
    @staticmethod
    def calculate_savi(nir_band: np.ndarray, red_band: np.ndarray, 
                      l: float = 0.5, nodata: Optional[float] = None) -> np.ndarray:
        """
        Calculate Soil Adjusted Vegetation Index (SAVI)
        SAVI = ((NIR - Red) / (NIR + Red + L)) * (1 + L)
        
        Args:
            nir_band: Near-infrared band data
            red_band: Red band data
            l: Soil brightness correction factor (default 0.5)
            nodata: No data value
            
        Returns:
            SAVI array
        """
        try:
            # Handle nodata values
            if nodata is not None:
                nir_band = np.where(nir_band == nodata, np.nan, nir_band)
                red_band = np.where(red_band == nodata, np.nan, red_band)
            
            # Avoid division by zero
            denominator = nir_band + red_band + l
            denominator = np.where(denominator == 0, np.nan, denominator)
            
            savi = ((nir_band - red_band) / denominator) * (1 + l)
            
            # Clip values to valid range [-1, 1]
            savi = np.clip(savi, -1, 1)
            
            return savi
            
        except Exception as e:
            logger.error(f"Error calculating SAVI: {str(e)}")
            return None
    
    @staticmethod
    def calculate_evi(nir_band: np.ndarray, red_band: np.ndarray, blue_band: np.ndarray,
                     nodata: Optional[float] = None) -> np.ndarray:
        """
        Calculate Enhanced Vegetation Index (EVI)
        EVI = 2.5 * ((NIR - Red) / (NIR + 6 * Red - 7.5 * Blue + 1))
        
        Args:
            nir_band: Near-infrared band data
            red_band: Red band data
            blue_band: Blue band data
            nodata: No data value
            
        Returns:
            EVI array
        """
        try:
            # Handle nodata values
            if nodata is not None:
                nir_band = np.where(nir_band == nodata, np.nan, nir_band)
                red_band = np.where(red_band == nodata, np.nan, red_band)
                blue_band = np.where(blue_band == nodata, np.nan, blue_band)
            
            # Avoid division by zero
            denominator = nir_band + 6 * red_band - 7.5 * blue_band + 1
            denominator = np.where(denominator == 0, np.nan, denominator)
            
            evi = 2.5 * ((nir_band - red_band) / denominator)
            
            # Clip values to valid range [-1, 1]
            evi = np.clip(evi, -1, 1)
            
            return evi
            
        except Exception as e:
            logger.error(f"Error calculating EVI: {str(e)}")
            return None
    
    @staticmethod
    def calculate_gci(nir_band: np.ndarray, green_band: np.ndarray,
                     nodata: Optional[float] = None) -> np.ndarray:
        """
        Calculate Green Chlorophyll Index (GCI)
        GCI = (NIR / Green) - 1
        
        Args:
            nir_band: Near-infrared band data
            green_band: Green band data
            nodata: No data value
            
        Returns:
            GCI array
        """
        try:
            # Handle nodata values
            if nodata is not None:
                nir_band = np.where(nir_band == nodata, np.nan, nir_band)
                green_band = np.where(green_band == nodata, np.nan, green_band)
            
            # Avoid division by zero
            green_band = np.where(green_band == 0, np.nan, green_band)
            
            gci = (nir_band / green_band) - 1
            
            return gci
            
        except Exception as e:
            logger.error(f"Error calculating GCI: {str(e)}")
            return None
    
    @staticmethod
    def calculate_custom_index(band1: np.ndarray, band2: np.ndarray, 
                             operation: str = 'difference', nodata: Optional[float] = None) -> np.ndarray:
        """
        Calculate custom vegetation index
        
        Args:
            band1: First band data
            band2: Second band data
            operation: Operation type ('difference', 'ratio', 'ndvi_like')
            nodata: No data value
            
        Returns:
            Custom index array
        """
        try:
            # Handle nodata values
            if nodata is not None:
                band1 = np.where(band1 == nodata, np.nan, band1)
                band2 = np.where(band2 == nodata, np.nan, band2)
            
            if operation == 'difference':
                result = band1 - band2
            elif operation == 'ratio':
                band2 = np.where(band2 == 0, np.nan, band2)
                result = band1 / band2
            elif operation == 'ndvi_like':
                denominator = band1 + band2
                denominator = np.where(denominator == 0, np.nan, denominator)
                result = (band1 - band2) / denominator
                result = np.clip(result, -1, 1)
            else:
                raise ValueError(f"Unknown operation: {operation}")
            
            return result
            
        except Exception as e:
            logger.error(f"Error calculating custom index: {str(e)}")
            return None
    
    @staticmethod
    def get_index_statistics(index_array: np.ndarray) -> Dict:
        """
        Calculate statistics for vegetation index
        
        Args:
            index_array: Vegetation index array
            
        Returns:
            Dictionary with statistics
        """
        try:
            # Remove NaN values
            valid_data = index_array[~np.isnan(index_array)]
            
            if len(valid_data) == 0:
                return {
                    'min': np.nan,
                    'max': np.nan,
                    'mean': np.nan,
                    'std': np.nan,
                    'percentile_25': np.nan,
                    'percentile_50': np.nan,
                    'percentile_75': np.nan,
                    'valid_pixels': 0,
                    'total_pixels': index_array.size
                }
            
            stats = {
                'min': float(np.min(valid_data)),
                'max': float(np.max(valid_data)),
                'mean': float(np.mean(valid_data)),
                'std': float(np.std(valid_data)),
                'percentile_25': float(np.percentile(valid_data, 25)),
                'percentile_50': float(np.percentile(valid_data, 50)),
                'percentile_75': float(np.percentile(valid_data, 75)),
                'valid_pixels': int(len(valid_data)),
                'total_pixels': int(index_array.size)
            }
            
            return stats
            
        except Exception as e:
            logger.error(f"Error calculating index statistics: {str(e)}")
            return None


def calculate_all_indices(file_path: str, band_mapping: Dict[str, int], 
                         nodata: Optional[float] = None) -> Dict[str, np.ndarray]:
    """
    Calculate all available vegetation indices for a dataset
    
    Args:
        file_path: Path to raster file
        band_mapping: Dictionary mapping band names to indices
        nodata: No data value
        
    Returns:
        Dictionary with calculated indices
    """
    try:
        indices = {}
        
        with rasterio.open(file_path) as src:
            # Read required bands
            bands_data = {}
            
            # Try to read common bands
            band_requirements = {
                'NDVI': ['NIR', 'Red'],
                'NDWI': ['Green', 'NIR'],
                'SAVI': ['NIR', 'Red'],
                'EVI': ['NIR', 'Red', 'Blue'],
                'GCI': ['NIR', 'Green']
            }
            
            # Read bands
            for band_name, band_idx in band_mapping.items():
                if band_name in ['NIR', 'Red', 'Green', 'Blue']:
                    bands_data[band_name] = src.read(band_idx)
            
            # Calculate indices
            if 'NIR' in bands_data and 'Red' in bands_data:
                indices['NDVI'] = AgricultureIndices.calculate_ndvi(
                    bands_data['NIR'], bands_data['Red'], nodata
                )
                indices['SAVI'] = AgricultureIndices.calculate_savi(
                    bands_data['NIR'], bands_data['Red'], nodata=nodata
                )
            
            if 'Green' in bands_data and 'NIR' in bands_data:
                indices['NDWI'] = AgricultureIndices.calculate_ndwi(
                    bands_data['Green'], bands_data['NIR'], nodata
                )
                indices['GCI'] = AgricultureIndices.calculate_gci(
                    bands_data['NIR'], bands_data['Green'], nodata
                )
            
            if 'NIR' in bands_data and 'Red' in bands_data and 'Blue' in bands_data:
                indices['EVI'] = AgricultureIndices.calculate_evi(
                    bands_data['NIR'], bands_data['Red'], bands_data['Blue'], nodata
                )
        
        return indices
        
    except Exception as e:
        logger.error(f"Error calculating all indices: {str(e)}")
        return {}
