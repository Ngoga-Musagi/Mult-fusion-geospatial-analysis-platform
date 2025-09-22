@echo off
echo Multi-fusion Geospatial Analytics Platform - Windows Installation
echo ================================================================

echo.
echo Step 1: Installing basic packages...
pip install -r requirements_simple.txt

echo.
echo Step 2: Attempting GDAL installation...
echo Trying conda-forge method...
pip install --only-binary=all GDAL

if %errorlevel% neq 0 (
    echo.
    echo GDAL installation failed. Please try one of these alternatives:
    echo.
    echo Option 1 - Use Conda (Recommended):
    echo   conda install -c conda-forge gdal
    echo.
    echo Option 2 - Download pre-compiled wheel:
    echo   Visit: https://www.lfd.uci.edu/~gohlke/pythonlibs/#gdal
    echo   Download GDAL wheel for your Python version
    echo   pip install downloaded_wheel_file.whl
    echo.
    echo Option 3 - Install Visual C++ Build Tools:
    echo   Download from: https://visualstudio.microsoft.com/visual-cpp-build-tools/
    echo   Then run: pip install GDAL
    echo.
    pause
    exit /b 1
)

echo.
echo Step 3: Testing installation...
python test_installation.py

if %errorlevel% equ 0 (
    echo.
    echo ================================================================
    echo Installation successful! 
    echo.
    echo To start the platform, run:
    echo   python app.py
    echo.
    echo Or use the startup script:
    echo   python run_platform.py
    echo ================================================================
) else (
    echo.
    echo Installation test failed. Please check the error messages above.
    echo You may need to install GDAL manually using one of the alternatives.
)

pause
