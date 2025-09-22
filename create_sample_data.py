"""
Create sample TIFF files for testing the platform
"""
import numpy as np
import rasterio
from rasterio.transform import from_bounds
import os

def create_sample_sentinel2():
    """Create a sample Sentinel-2 TIFF file"""
    print("Creating sample Sentinel-2 data...")
    
    # Define parameters
    width, height = 100, 100
    bounds = (116.0, 39.0, 116.1, 39.1)  # Beijing area
    crs = 'EPSG:4326'
    
    # Create transform
    transform = from_bounds(*bounds, width, height)
    
    # Create sample data for different bands
    bands = {
        'Blue': np.random.normal(0.3, 0.1, (height, width)),
        'Green': np.random.normal(0.4, 0.1, (height, width)),
        'Red': np.random.normal(0.2, 0.1, (height, width)),
        'NIR': np.random.normal(0.6, 0.1, (height, width)),
        'SWIR1': np.random.normal(0.5, 0.1, (height, width)),
        'SWIR2': np.random.normal(0.4, 0.1, (height, width))
    }
    
    # Add some vegetation pattern
    x, y = np.meshgrid(np.linspace(0, 1, width), np.linspace(0, 1, height))
    vegetation_mask = np.sin(x * np.pi) * np.cos(y * np.pi) > 0.2
    
    # Enhance NIR and reduce Red in vegetation areas
    bands['NIR'][vegetation_mask] += 0.2
    bands['Red'][vegetation_mask] -= 0.1
    
    # Ensure values are in valid range
    for band_name, data in bands.items():
        bands[band_name] = np.clip(data, 0, 1)
    
    # Write to file
    filename = 'sample_sentinel2.tif'
    with rasterio.open(
        filename,
        'w',
        driver='GTiff',
        height=height,
        width=width,
        count=len(bands),
        dtype=rasterio.float32,
        crs=crs,
        transform=transform,
        compress='lzw'
    ) as dst:
        for i, (band_name, data) in enumerate(bands.items(), 1):
            dst.write(data, i)
            dst.set_band_description(i, band_name)
    
    print(f"✓ Created {filename}")
    return filename

def create_sample_hyperspectral():
    """Create a sample Hyperspectral TIFF file"""
    print("Creating sample Hyperspectral data...")
    
    # Define parameters
    width, height = 100, 100
    bounds = (116.0, 39.0, 116.1, 39.1)  # Same area as Sentinel-2
    crs = 'EPSG:4326'
    
    # Create transform
    transform = from_bounds(*bounds, width, height)
    
    # Create hyperspectral data (50 bands from 400nm to 1000nm)
    num_bands = 50
    wavelengths = np.linspace(400, 1000, num_bands)
    
    # Create base data
    base_data = np.random.normal(0.3, 0.1, (height, width))
    
    # Add spectral signatures for different materials
    x, y = np.meshgrid(np.linspace(0, 1, width), np.linspace(0, 1, height))
    
    # Vegetation signature (high in NIR, low in red)
    vegetation_mask = (x > 0.3) & (x < 0.7) & (y > 0.3) & (y < 0.7)
    
    # Water signature (high absorption in NIR)
    water_mask = (x > 0.7) & (y > 0.7)
    
    # Soil signature (relatively flat spectrum)
    soil_mask = ~(vegetation_mask | water_mask)
    
    # Create spectral data
    spectral_data = np.zeros((num_bands, height, width))
    
    for i, wavelength in enumerate(wavelengths):
        band_data = base_data.copy()
        
        # Vegetation signature
        if 700 <= wavelength <= 900:  # NIR region
            band_data[vegetation_mask] += 0.3
        elif 600 <= wavelength <= 700:  # Red region
            band_data[vegetation_mask] -= 0.2
        
        # Water signature
        if wavelength > 700:  # High absorption in NIR
            band_data[water_mask] -= 0.4
        
        # Soil signature (relatively flat)
        band_data[soil_mask] += np.random.normal(0, 0.05)
        
        # Ensure values are in valid range
        band_data = np.clip(band_data, 0, 1)
        spectral_data[i] = band_data
    
    # Write to file
    filename = 'sample_hyperspectral.tif'
    with rasterio.open(
        filename,
        'w',
        driver='GTiff',
        height=height,
        width=width,
        count=num_bands,
        dtype=rasterio.float32,
        crs=crs,
        transform=transform,
        compress='lzw'
    ) as dst:
        for i in range(num_bands):
            dst.write(spectral_data[i], i + 1)
            dst.set_band_description(i + 1, f'{wavelengths[i]:.0f}nm')
    
    print(f"✓ Created {filename}")
    return filename

def create_sample_drone():
    """Create a sample Drone RGB TIFF file"""
    print("Creating sample Drone data...")
    
    # Define parameters
    width, height = 200, 200  # Higher resolution
    bounds = (116.0, 39.0, 116.1, 39.1)  # Same area
    crs = 'EPSG:4326'
    
    # Create transform
    transform = from_bounds(*bounds, width, height)
    
    # Create RGB data
    rgb_data = np.zeros((3, height, width))
    
    # Create a more detailed pattern
    x, y = np.meshgrid(np.linspace(0, 1, width), np.linspace(0, 1, height))
    
    # Create different land cover types
    vegetation = (x > 0.2) & (x < 0.8) & (y > 0.2) & (y < 0.8)
    water = (x > 0.8) & (y > 0.8)
    urban = (x < 0.2) | (y < 0.2)
    
    # Red channel
    rgb_data[0] = np.random.normal(0.3, 0.1, (height, width))
    rgb_data[0][vegetation] = np.random.normal(0.2, 0.05, np.sum(vegetation))
    rgb_data[0][water] = np.random.normal(0.1, 0.02, np.sum(water))
    rgb_data[0][urban] = np.random.normal(0.4, 0.1, np.sum(urban))
    
    # Green channel
    rgb_data[1] = np.random.normal(0.3, 0.1, (height, width))
    rgb_data[1][vegetation] = np.random.normal(0.5, 0.1, np.sum(vegetation))
    rgb_data[1][water] = np.random.normal(0.2, 0.05, np.sum(water))
    rgb_data[1][urban] = np.random.normal(0.3, 0.1, np.sum(urban))
    
    # Blue channel
    rgb_data[2] = np.random.normal(0.3, 0.1, (height, width))
    rgb_data[2][vegetation] = np.random.normal(0.2, 0.05, np.sum(vegetation))
    rgb_data[2][water] = np.random.normal(0.4, 0.1, np.sum(water))
    rgb_data[2][urban] = np.random.normal(0.3, 0.1, np.sum(urban))
    
    # Ensure values are in valid range
    rgb_data = np.clip(rgb_data, 0, 1)
    
    # Write to file
    filename = 'sample_drone.tif'
    with rasterio.open(
        filename,
        'w',
        driver='GTiff',
        height=height,
        width=width,
        count=3,
        dtype=rasterio.float32,
        crs=crs,
        transform=transform,
        compress='lzw'
    ) as dst:
        for i in range(3):
            dst.write(rgb_data[i], i + 1)
            dst.set_band_description(i + 1, ['Red', 'Green', 'Blue'][i])
    
    print(f"✓ Created {filename}")
    return filename

def main():
    """Create all sample data files"""
    print("Creating sample data files for testing...")
    print("=" * 50)
    
    try:
        # Create sample files
        sentinel_file = create_sample_sentinel2()
        hyper_file = create_sample_hyperspectral()
        drone_file = create_sample_drone()
        
        print("\n" + "=" * 50)
        print("✓ All sample files created successfully!")
        print("\nFiles created:")
        print(f"- {sentinel_file} (Sentinel-2 data)")
        print(f"- {hyper_file} (Hyperspectral data)")
        print(f"- {drone_file} (Drone RGB data)")
        
        print("\nYou can now use these files to test the platform:")
        print("1. Start the application: python app.py")
        print("2. Upload the sample files in the web interface")
        print("3. Test band fusion and agriculture analysis features")
        
    except Exception as e:
        print(f"❌ Error creating sample files: {e}")
        return False
    
    return True

if __name__ == "__main__":
    main()
