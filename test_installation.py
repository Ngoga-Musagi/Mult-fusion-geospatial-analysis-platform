"""
Test script to verify installation and basic functionality
"""
import sys
import importlib

def test_imports():
    """Test if all required packages can be imported"""
    required_packages = [
        'dash',
        'dash_bootstrap_components',
        'plotly',
        'rasterio',
        'numpy',
        'pandas',
        'PIL',
        'scipy'
    ]
    
    print("Testing package imports...")
    failed_imports = []
    
    for package in required_packages:
        try:
            importlib.import_module(package)
            print(f"✓ {package}")
        except ImportError as e:
            print(f"✗ {package}: {e}")
            failed_imports.append(package)
    
    if failed_imports:
        print(f"\nFailed imports: {failed_imports}")
        print("Please install missing packages using: pip install -r requirements.txt")
        return False
    else:
        print("\n✓ All packages imported successfully!")
        return True

def test_utils():
    """Test utility modules"""
    print("\nTesting utility modules...")
    
    try:
        from utils.raster_utils import RasterProcessor, detect_sentinel2_bands
        print("✓ raster_utils")
    except ImportError as e:
        print(f"✗ raster_utils: {e}")
        return False
    
    try:
        from utils.agriculture_indices import AgricultureIndices
        print("✓ agriculture_indices")
    except ImportError as e:
        print(f"✗ agriculture_indices: {e}")
        return False
    
    try:
        from utils.band_fusion import BandFusion
        print("✓ band_fusion")
    except ImportError as e:
        print(f"✗ band_fusion: {e}")
        return False
    
    try:
        from utils.map_utils import MapVisualizer
        print("✓ map_utils")
    except ImportError as e:
        print(f"✗ map_utils: {e}")
        return False
    
    print("\n✓ All utility modules imported successfully!")
    return True

def test_basic_functionality():
    """Test basic functionality"""
    print("\nTesting basic functionality...")
    
    try:
        from utils.raster_utils import RasterProcessor
        processor = RasterProcessor()
        print("✓ RasterProcessor initialization")
    except Exception as e:
        print(f"✗ RasterProcessor: {e}")
        return False
    
    try:
        from utils.agriculture_indices import AgricultureIndices
        import numpy as np
        
        # Test NDVI calculation with dummy data
        nir = np.array([[0.8, 0.9], [0.7, 0.8]])
        red = np.array([[0.2, 0.3], [0.1, 0.2]])
        ndvi = AgricultureIndices.calculate_ndvi(nir, red)
        
        if ndvi is not None and not np.isnan(ndvi).all():
            print("✓ NDVI calculation")
        else:
            print("✗ NDVI calculation failed")
            return False
    except Exception as e:
        print(f"✗ NDVI calculation: {e}")
        return False
    
    try:
        from utils.band_fusion import BandFusion
        fusion = BandFusion()
        print("✓ BandFusion initialization")
    except Exception as e:
        print(f"✗ BandFusion: {e}")
        return False
    
    try:
        from utils.map_utils import MapVisualizer
        visualizer = MapVisualizer()
        print("✓ MapVisualizer initialization")
    except Exception as e:
        print(f"✗ MapVisualizer: {e}")
        return False
    
    print("\n✓ All basic functionality tests passed!")
    return True

def main():
    """Run all tests"""
    print("Multi-fusion Geospatial Analytics Platform - Installation Test")
    print("=" * 60)
    
    # Test imports
    if not test_imports():
        print("\n❌ Installation test failed!")
        sys.exit(1)
    
    # Test utility modules
    if not test_utils():
        print("\n❌ Utility modules test failed!")
        sys.exit(1)
    
    # Test basic functionality
    if not test_basic_functionality():
        print("\n❌ Basic functionality test failed!")
        sys.exit(1)
    
    print("\n" + "=" * 60)
    print("🎉 All tests passed! The platform is ready to use.")
    print("\nTo start the application, run:")
    print("python app.py")
    print("\nThen open your browser to: http://localhost:8050")

if __name__ == "__main__":
    main()