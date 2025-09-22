# Windows Installation Guide

## GDAL Installation Issue Fix

The GDAL installation failed because it requires Microsoft Visual C++ Build Tools. Here are several solutions:

### Option 1: Use Conda (Recommended)

Conda provides pre-compiled GDAL packages that don't require compilation:

```bash
# Install Miniconda if you don't have it
# Download from: https://docs.conda.io/en/latest/miniconda.html

# Create a new conda environment
conda create -n geospatial python=3.11

# Activate the environment
conda activate geospatial

# Install GDAL and other geospatial packages via conda
conda install -c conda-forge gdal rasterio geopandas

# Install remaining packages via pip
pip install dash==2.14.1 dash-leaflet==0.1.2 plotly==5.17.0 numpy==1.24.3 scikit-image==0.21.0 pillow==10.0.0 dash-bootstrap-components==1.5.0 pandas==2.0.3 folium==0.14.0
```

### Option 2: Use Pre-compiled GDAL Wheels

Install GDAL from pre-compiled wheels:

```bash
# First, install the updated requirements (without GDAL)
pip install -r requirements.txt

# Then install GDAL from a pre-compiled wheel
pip install GDAL --find-links https://www.lfd.uci.edu/~gohlke/pythonlibs/#gdal

# Or try this alternative:
pip install --only-binary=all GDAL
```

### Option 3: Install Microsoft Visual C++ Build Tools

If you prefer to compile from source:

1. Download Microsoft C++ Build Tools from: https://visualstudio.microsoft.com/visual-cpp-build-tools/
2. Install with "C++ build tools" workload
3. Restart your terminal
4. Run: `pip install -r requirements.txt`

### Option 4: Use OSGeo4W (Alternative)

1. Download OSGeo4W from: https://trac.osgeo.org/osgeo4w/
2. Install with GDAL package
3. Add OSGeo4W to your PATH
4. Install Python packages: `pip install -r requirements.txt`

## Quick Fix Commands

Run these commands in your activated virtual environment:

```bash
# Method 1: Try conda-forge
conda install -c conda-forge gdal

# Method 2: Try pre-compiled wheel
pip install --only-binary=all GDAL

# Method 3: Try specific version
pip install GDAL==3.7.2 --find-links https://www.lfd.uci.edu/~gohlke/pythonlibs/#gdal
```

## Verify Installation

After successful installation, test with:

```bash
python test_installation.py
```

## Alternative: Simplified Requirements

If GDAL continues to cause issues, you can use this simplified requirements file:

```bash
pip install dash dash-leaflet plotly rasterio numpy scikit-image pillow dash-bootstrap-components pandas folium
```

Note: Some advanced geospatial features may be limited without GDAL, but the core platform will still work.

## Troubleshooting

### Common Issues:

1. **"Microsoft Visual C++ 14.0 required"**
   - Use conda installation method (Option 1)

2. **"Failed building wheel for gdal"**
   - Try pre-compiled wheels (Option 2)

3. **Import errors after installation**
   - Restart your terminal/IDE
   - Check if virtual environment is activated

4. **Permission errors**
   - Run terminal as Administrator
   - Or use `--user` flag: `pip install --user -r requirements.txt`

### Success Indicators:

- `python -c "import gdal; print('GDAL imported successfully')"` should work
- `python test_installation.py` should pass all tests
- The platform should start without errors: `python app.py`
