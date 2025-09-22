# Multi-fusion Geospatial Analytics Platform

A comprehensive Dash-based platform for analyzing agricultural imagery data including Sentinel-2, Hyperspectral, and Drone imagery. The platform provides advanced band fusion capabilities and agriculture-specific vegetation index calculations.

## Features

### 🛰️ Multi-source Data Support
- **Sentinel-2 Imagery**: Multi-band TIFF files with automatic band detection
- **Hyperspectral Imagery**: High-spectral resolution TIFF/HDF files
- **Drone Imagery**: RGB/multispectral TIFF/PNG files for validation and labeling

### 🔗 Band Fusion & Management
- Automatic band detection and mapping
- Interactive band selection for fusion
- Real-time validation of band combinations
- Support for fusing Sentinel-2 with Hyperspectral data

### 🗺️ Interactive Visualization
- Interactive map display with raster bounds
- RGB composite visualization
- Single band visualization with multiple colormaps
- Real-time image processing and display

### 🌱 Agriculture Analysis Tools
- **NDVI** (Normalized Difference Vegetation Index)
- **NDWI** (Normalized Difference Water Index)
- **SAVI** (Soil Adjusted Vegetation Index)
- **EVI** (Enhanced Vegetation Index)
- **GCI** (Green Chlorophyll Index)
- Custom vegetation index calculations

### 📊 Advanced Processing
- Large file handling with automatic resampling
- Nodata pixel masking
- Statistical analysis of vegetation indices
- Export capabilities for analysis results

## Installation

### Prerequisites
- Python 3.8 or higher
- GDAL library (for geospatial data processing)

### Windows Installation
```bash
# Install GDAL (if not already installed)
# Download from: https://www.lfd.uci.edu/~gohlke/pythonlibs/#gdal
# Or use conda:
conda install -c conda-forge gdal

# Install Python dependencies
pip install -r requirements.txt
```

### Linux/Mac Installation
```bash
# Install GDAL system dependencies
# Ubuntu/Debian:
sudo apt-get install gdal-bin libgdal-dev

# macOS:
brew install gdal

# Install Python dependencies
pip install -r requirements.txt
```

## Usage

### Starting the Application
```bash
python app.py
```

The application will be available at `http://localhost:8050`

### Workflow

1. **Upload Data**
   - Upload Sentinel-2 TIFF files
   - Upload Hyperspectral TIFF files
   - Upload Drone imagery for validation

2. **Band Management**
   - Review detected bands for each dataset
   - Select bands for fusion operations
   - Validate band combinations

3. **Band Fusion**
   - Choose bands from Sentinel-2 and Hyperspectral data
   - Execute fusion to create combined dataset
   - Review fusion results and metadata

4. **Visualization**
   - Select dataset and visualization mode
   - Choose bands for RGB composite or single band display
   - View results on interactive map

5. **Agriculture Analysis**
   - Calculate vegetation indices (NDVI, NDWI, SAVI, EVI)
   - View statistical results and visualizations
   - Export analysis results

## File Formats Supported

### Input Formats
- **TIFF**: GeoTIFF files with multi-band support
- **HDF**: Hyperspectral data files
- **PNG**: Drone imagery files

### Band Requirements
- **Sentinel-2**: Minimum 4 bands (Red, Green, Blue, NIR)
- **Hyperspectral**: Any number of bands (automatically detected)
- **Drone**: RGB or multispectral bands

## Technical Architecture

### Core Components
- **RasterProcessor**: Handles TIFF file reading and processing
- **AgricultureIndices**: Calculates vegetation indices
- **BandFusion**: Manages band fusion operations
- **MapVisualizer**: Creates map visualizations

### Key Features
- **Large File Handling**: Automatic resampling for files > 1000x1000 pixels
- **Memory Optimization**: Efficient processing of multi-band rasters
- **Error Handling**: Comprehensive error management and user feedback
- **Temporary File Management**: Automatic cleanup of processed files

## Agriculture-Specific Features

### Vegetation Indices
- **NDVI**: `(NIR - Red) / (NIR + Red)` - Vegetation health
- **NDWI**: `(Green - NIR) / (Green + NIR)` - Water content
- **SAVI**: `((NIR - Red) / (NIR + Red + L)) * (1 + L)` - Soil-adjusted vegetation
- **EVI**: `2.5 * ((NIR - Red) / (NIR + 6*Red - 7.5*Blue + 1))` - Enhanced vegetation

### Band Fusion Methods
- **Concatenation**: Simple band stacking
- **Weighted Average**: Equal-weight combination
- **PCA-based**: Principal component analysis (future enhancement)

## Troubleshooting

### Common Issues

1. **GDAL Installation Issues**
   ```bash
   # Try conda installation
   conda install -c conda-forge gdal
   ```

2. **Large File Processing**
   - Files are automatically resampled for display
   - Original resolution is preserved for analysis
   - Consider using smaller test files for initial setup

3. **Memory Issues**
   - The platform automatically handles large files
   - Temporary files are cleaned up automatically
   - Restart the application if memory issues persist

### Performance Optimization
- Use smaller test files for development
- Close other applications to free memory
- Consider using SSD storage for better I/O performance

## Development

### Project Structure
```
├── app.py                 # Main Dash application
├── requirements.txt       # Python dependencies
├── utils/
│   ├── raster_utils.py   # Raster processing utilities
│   ├── agriculture_indices.py  # Vegetation index calculations
│   ├── band_fusion.py    # Band fusion operations
│   └── map_utils.py      # Map visualization utilities
└── README.md             # This file
```

### Adding New Features
1. Create utility functions in appropriate `utils/` modules
2. Add UI components to `app.py`
3. Implement callbacks for user interactions
4. Test with sample data files

## License

This project is open source and available under the MIT License.

## Support

For issues and questions:
1. Check the troubleshooting section
2. Review error messages in the application console
3. Ensure all dependencies are properly installed
4. Verify file formats and band requirements

## Future Enhancements

- [ ] Machine learning-based band selection
- [ ] Advanced fusion algorithms (PCA, ICA)
- [ ] Export functionality for fused datasets
- [ ] Batch processing capabilities
- [ ] Cloud storage integration
- [ ] Real-time satellite data integration
