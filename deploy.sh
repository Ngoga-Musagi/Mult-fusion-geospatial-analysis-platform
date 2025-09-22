#!/bin/bash

# AgriGeo Analytics Platform - GCP Deployment Script
# This script deploys your Dash application to Google Cloud Run

set -e  # Exit on any error

# Configuration variables
PROJECT_ID=""  # Set your GCP project ID here
SERVICE_NAME="agrigeo-analytics"
REGION="us-central1"  # Change this to your preferred region
IMAGE_NAME="gcr.io/${PROJECT_ID}/${SERVICE_NAME}"
PORT=8080

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

# Function to print colored output
print_status() {
    echo -e "${BLUE}[INFO]${NC} $1"
}

print_success() {
    echo -e "${GREEN}[SUCCESS]${NC} $1"
}

print_warning() {
    echo -e "${YELLOW}[WARNING]${NC} $1"
}

print_error() {
    echo -e "${RED}[ERROR]${NC} $1"
}

# Function to check if a command exists
command_exists() {
    command -v "$1" >/dev/null 2>&1
}

# Check prerequisites
check_prerequisites() {
    print_status "Checking prerequisites..."
    
    if ! command_exists gcloud; then
        print_error "Google Cloud SDK (gcloud) is not installed. Please install it first."
        echo "Visit: https://cloud.google.com/sdk/docs/install"
        exit 1
    fi
    
    if ! command_exists docker; then
        print_error "Docker is not installed. Please install it first."
        echo "Visit: https://docs.docker.com/get-docker/"
        exit 1
    fi
    
    print_success "All prerequisites are installed."
}

# Function to get or set project ID
setup_project() {
    if [ -z "$PROJECT_ID" ]; then
        print_warning "PROJECT_ID is not set in the script."
        echo "Available projects:"
        gcloud projects list --format="table(projectId,name)"
        echo
        read -p "Enter your GCP Project ID: " PROJECT_ID
        
        if [ -z "$PROJECT_ID" ]; then
            print_error "Project ID cannot be empty."
            exit 1
        fi
    fi
    
    print_status "Setting project to: $PROJECT_ID"
    gcloud config set project $PROJECT_ID
    
    # Update IMAGE_NAME with the correct project ID
    IMAGE_NAME="gcr.io/${PROJECT_ID}/${SERVICE_NAME}"
}

# Enable required APIs
enable_apis() {
    print_status "Enabling required GCP APIs..."
    
    gcloud services enable cloudbuild.googleapis.com
    gcloud services enable run.googleapis.com
    gcloud services enable containerregistry.googleapis.com
    
    print_success "APIs enabled successfully."
}

# Create utility files if they don't exist
create_utils() {
    print_status "Creating utility modules..."
    
    mkdir -p utils
    
    # Create raster_utils.py if it doesn't exist
    if [ ! -f "utils/raster_utils.py" ]; then
        cat > utils/raster_utils.py << 'EOF'
"""
Raster utilities for geospatial data processing
"""
import rasterio
import numpy as np
from typing import Dict, List, Tuple, Optional

class RasterProcessor:
    def __init__(self):
        pass
    
    def read_raster_info(self, file_path: str) -> Dict:
        """Read basic raster information"""
        with rasterio.open(file_path) as src:
            return {
                'count': src.count,
                'width': src.width,
                'height': src.height,
                'bounds': src.bounds,
                'crs': src.crs,
                'nodata': src.nodata,
                'dtype': str(src.dtype)
            }
    
    def read_bands(self, file_path: str, band_indices: List[int]) -> Tuple[np.ndarray, Dict]:
        """Read specific bands from raster"""
        with rasterio.open(file_path) as src:
            bands = []
            for band_idx in band_indices:
                band_data = src.read(band_idx)
                bands.append(band_data)
            
            return np.array(bands), {
                'bounds': src.bounds,
                'crs': src.crs,
                'nodata': src.nodata
            }

def detect_sentinel2_bands(file_path: str) -> Dict[str, int]:
    """Detect Sentinel-2 bands based on file structure"""
    with rasterio.open(file_path) as src:
        band_count = src.count
        
    # Default Sentinel-2 band mapping
    if band_count >= 4:
        return {
            'Blue': 1,
            'Green': 2, 
            'Red': 3,
            'NIR': 4
        }
    elif band_count == 3:
        return {
            'Red': 1,
            'Green': 2,
            'Blue': 3
        }
    else:
        return {'Band1': 1}

def detect_hyperspectral_bands(file_path: str) -> Dict[str, int]:
    """Detect hyperspectral bands"""
    with rasterio.open(file_path) as src:
        band_count = src.count
    
    bands = {}
    for i in range(1, min(band_count + 1, 51)):  # Limit to 50 bands for display
        bands[f'Band_{i}'] = i
    
    return bands
EOF
        print_status "Created utils/raster_utils.py"
    fi
    
    # Create agriculture_indices.py if it doesn't exist
    if [ ! -f "utils/agriculture_indices.py" ]; then
        cat > utils/agriculture_indices.py << 'EOF'
"""
Agriculture indices calculations
"""
import numpy as np
from typing import Optional

class AgricultureIndices:
    @staticmethod
    def calculate_ndvi(nir: np.ndarray, red: np.ndarray, nodata: Optional[float] = None) -> np.ndarray:
        """Calculate NDVI (Normalized Difference Vegetation Index)"""
        # Handle nodata values
        if nodata is not None:
            mask = (nir == nodata) | (red == nodata)
            nir = np.where(mask, np.nan, nir)
            red = np.where(mask, np.nan, red)
        
        # Avoid division by zero
        denominator = nir + red
        denominator = np.where(denominator == 0, np.nan, denominator)
        
        ndvi = (nir - red) / denominator
        return np.clip(ndvi, -1, 1)
    
    @staticmethod
    def calculate_ndwi(green: np.ndarray, nir: np.ndarray, nodata: Optional[float] = None) -> np.ndarray:
        """Calculate NDWI (Normalized Difference Water Index)"""
        if nodata is not None:
            mask = (green == nodata) | (nir == nodata)
            green = np.where(mask, np.nan, green)
            nir = np.where(mask, np.nan, nir)
        
        denominator = green + nir
        denominator = np.where(denominator == 0, np.nan, denominator)
        
        ndwi = (green - nir) / denominator
        return np.clip(ndwi, -1, 1)
    
    @staticmethod
    def calculate_savi(nir: np.ndarray, red: np.ndarray, L: float = 0.5, nodata: Optional[float] = None) -> np.ndarray:
        """Calculate SAVI (Soil Adjusted Vegetation Index)"""
        if nodata is not None:
            mask = (nir == nodata) | (red == nodata)
            nir = np.where(mask, np.nan, nir)
            red = np.where(mask, np.nan, red)
        
        denominator = nir + red + L
        denominator = np.where(denominator == 0, np.nan, denominator)
        
        savi = ((nir - red) / denominator) * (1 + L)
        return savi
    
    @staticmethod
    def calculate_evi(nir: np.ndarray, red: np.ndarray, blue: np.ndarray, nodata: Optional[float] = None) -> np.ndarray:
        """Calculate EVI (Enhanced Vegetation Index)"""
        if nodata is not None:
            mask = (nir == nodata) | (red == nodata) | (blue == nodata)
            nir = np.where(mask, np.nan, nir)
            red = np.where(mask, np.nan, red)
            blue = np.where(mask, np.nan, blue)
        
        denominator = nir + 6 * red - 7.5 * blue + 1
        denominator = np.where(denominator == 0, np.nan, denominator)
        
        evi = 2.5 * ((nir - red) / denominator)
        return evi

def calculate_all_indices(bands: dict, nodata: Optional[float] = None) -> dict:
    """Calculate all available indices based on available bands"""
    indices = {}
    
    if 'NIR' in bands and 'Red' in bands:
        indices['NDVI'] = AgricultureIndices.calculate_ndvi(bands['NIR'], bands['Red'], nodata)
        indices['SAVI'] = AgricultureIndices.calculate_savi(bands['NIR'], bands['Red'], nodata=nodata)
    
    if 'Green' in bands and 'NIR' in bands:
        indices['NDWI'] = AgricultureIndices.calculate_ndwi(bands['Green'], bands['NIR'], nodata)
    
    if 'NIR' in bands and 'Red' in bands and 'Blue' in bands:
        indices['EVI'] = AgricultureIndices.calculate_evi(bands['NIR'], bands['Red'], bands['Blue'], nodata)
    
    return indices
EOF
        print_status "Created utils/agriculture_indices.py"
    fi
    
    # Create map_utils.py if it doesn't exist
    if [ ! -f "utils/map_utils.py" ]; then
        cat > utils/map_utils.py << 'EOF'
"""
Map visualization utilities
"""
import plotly.graph_objs as go
from typing import Dict, Any

class MapVisualizer:
    def __init__(self):
        pass
    
    def create_basic_map(self, bounds: Dict, title: str = "Map") -> go.Figure:
        """Create a basic map visualization"""
        fig = go.Figure()
        
        # Add bounds rectangle
        fig.add_shape(
            type="rect",
            x0=bounds['left'], y0=bounds['bottom'],
            x1=bounds['right'], y1=bounds['top'],
            line=dict(color="red", width=2),
            fillcolor="rgba(255, 0, 0, 0.1)"
        )
        
        fig.update_layout(
            title=title,
            xaxis_title="Longitude",
            yaxis_title="Latitude",
            height=400
        )
        
        return fig

def create_map_component(data: Dict[str, Any]) -> go.Figure:
    """Create a map component from geospatial data"""
    visualizer = MapVisualizer()
    return visualizer.create_basic_map(data.get('bounds', {}))
EOF
        print_status "Created utils/map_utils.py"
    fi
    
    # Create __init__.py files
    touch utils/__init__.py
    
    print_success "Utility modules created successfully."
}

# Modify app_solid.py for GCP deployment
modify_app_for_gcp() {
    print_status "Modifying app_solid.py for GCP deployment..."
    
    # Create a backup
    cp app_solid.py app_solid.py.backup
    
    # Modify the app to use PORT environment variable
    sed -i "s/app.run_server(debug=True, host='0.0.0.0', port=8050)/app.run_server(debug=False, host='0.0.0.0', port=int(os.environ.get('PORT', 8080)))/" app_solid.py
    
    print_success "App modified for GCP deployment."
}

# Build and push Docker image
build_and_push() {
    print_status "Building Docker image..."
    
    docker build -t $IMAGE_NAME .
    
    print_status "Pushing image to Google Container Registry..."
    docker push $IMAGE_NAME
    
    print_success "Image built and pushed successfully."
}

# Deploy to Cloud Run
deploy_to_cloud_run() {
    print_status "Deploying to Cloud Run..."
    
    gcloud run deploy $SERVICE_NAME \
        --image $IMAGE_NAME \
        --platform managed \
        --region $REGION \
        --allow-unauthenticated \
        --port $PORT \
        --memory 2Gi \
        --cpu 1 \
        --timeout 3600 \
        --max-instances 10
    
    print_success "Deployment completed!"
    
    # Get the service URL
    SERVICE_URL=$(gcloud run services describe $SERVICE_NAME --platform managed --region $REGION --format 'value(status.url)')
    
    print_success "Your application is now available at: $SERVICE_URL"
}

# Cleanup function
cleanup() {
    print_status "Cleaning up temporary files..."
    
    # Remove backup file
    if [ -f "app_solid.py.backup" ]; then
        mv app_solid.py.backup app_solid.py
        print_status "Restored original app_solid.py"
    fi
}

# Main deployment function
main() {
    print_status "Starting AgriGeo Analytics Platform deployment to GCP..."
    
    # Set trap to cleanup on exit
    trap cleanup EXIT
    
    check_prerequisites
    setup_project
    enable_apis
    create_utils
    modify_app_for_gcp
    build_and_push
    deploy_to_cloud_run
    
    print_success "Deployment completed successfully!"
    echo
    print_status "You can manage your deployment with these commands:"
    echo "  - View logs: gcloud run logs tail $SERVICE_NAME --region $REGION"
    echo "  - Update service: Re-run this script"
    echo "  - Delete service: gcloud run services delete $SERVICE_NAME --region $REGION"
}

# Help function
show_help() {
    echo "AgriGeo Analytics Platform - GCP Deployment Script"
    echo
    echo "Usage: $0 [OPTIONS]"
    echo
    echo "Options:"
    echo "  -h, --help     Show this help message"
    echo "  -p, --project  Set GCP project ID"
    echo "  -r, --region   Set GCP region (default: us-central1)"
    echo "  -s, --service  Set service name (default: agrigeo-analytics)"
    echo
    echo "Example:"
    echo "  $0 -p my-project-id -r europe-west1 -s my-agrigeo-app"
}

# Parse command line arguments
while [[ $# -gt 0 ]]; do
    case $1 in
        -h|--help)
            show_help
            exit 0
            ;;
        -p|--project)
            PROJECT_ID="$2"
            shift 2
            ;;
        -r|--region)
            REGION="$2"
            shift 2
            ;;
        -s|--service)
            SERVICE_NAME="$2"
            shift 2
            ;;
        *)
            print_error "Unknown option: $1"
            show_help
            exit 1
            ;;
    esac
done

# Run main function
main