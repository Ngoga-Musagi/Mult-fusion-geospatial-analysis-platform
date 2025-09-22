"""
Startup script for the Multi-fusion Geospatial Analytics Platform
"""
import os
import sys
import subprocess
import webbrowser
import time
import threading

def check_dependencies():
    """Check if all required dependencies are installed"""
    print("Checking dependencies...")
    
    required_packages = [
        'dash', 'dash_bootstrap_components', 'plotly', 
        'rasterio', 'numpy', 'pandas', 'PIL', 'scipy'
    ]
    
    missing_packages = []
    
    for package in required_packages:
        try:
            __import__(package)
        except ImportError:
            missing_packages.append(package)
    
    if missing_packages:
        print(f"❌ Missing packages: {', '.join(missing_packages)}")
        print("Please install them using: pip install -r requirements.txt")
        return False
    
    print("✓ All dependencies are installed")
    return True

def create_sample_data():
    """Create sample data if it doesn't exist"""
    sample_files = ['sample_sentinel2.tif', 'sample_hyperspectral.tif', 'sample_drone.tif']
    
    if not all(os.path.exists(f) for f in sample_files):
        print("Creating sample data files...")
        try:
            subprocess.run([sys.executable, 'create_sample_data.py'], check=True)
            print("✓ Sample data created")
        except subprocess.CalledProcessError:
            print("⚠️  Could not create sample data, but the platform will still work")
    else:
        print("✓ Sample data already exists")

def open_browser():
    """Open browser after a short delay"""
    time.sleep(2)
    webbrowser.open('http://localhost:8050')

def main():
    """Main startup function"""
    print("Multi-fusion Geospatial Analytics Platform")
    print("=" * 50)
    
    # Check dependencies
    if not check_dependencies():
        return
    
    # Create sample data
    create_sample_data()
    
    print("\nStarting the platform...")
    print("The application will be available at: http://localhost:8050")
    print("Press Ctrl+C to stop the server")
    print("=" * 50)
    
    # Open browser in a separate thread
    browser_thread = threading.Thread(target=open_browser)
    browser_thread.daemon = True
    browser_thread.start()
    
    try:
        # Start the Dash application
        subprocess.run([sys.executable, 'app.py'])
    except KeyboardInterrupt:
        print("\n\nShutting down the platform...")
        print("Thank you for using the Multi-fusion Geospatial Analytics Platform!")

if __name__ == "__main__":
    main()
