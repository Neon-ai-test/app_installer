@echo off
chcp 65001 >nul
echo ========================================
echo   App Installer Builder
echo ========================================
echo.

:: Check if PyInstaller is installed
python -c "import PyInstaller" 2>nul
if %errorlevel% neq 0 (
    echo [ERROR] PyInstaller not found
    echo.
    echo Installing PyInstaller...
    pip install pyinstaller
    if %errorlevel% neq 0 (
        echo [ERROR] Failed to install PyInstaller
        pause
        exit /b 1
    )
)

echo [OK] PyInstaller ready
echo.

:: Select build version
echo Select build version:
echo   1. GUI version (Recommended)
echo   2. CLI version
echo   3. Both versions
echo.
set /p choice="Enter option (1/2/3): "

if "%choice%"=="1" goto build_gui
if "%choice%"=="2" goto build_cli
if "%choice%"=="3" goto build_both
echo [ERROR] Invalid option
pause
exit /b 1

:build_gui
echo.
echo ========================================
echo   Building GUI version
echo ========================================
echo.
python -m PyInstaller build_gui.spec --clean --noconfirm
if %errorlevel% neq 0 (
    echo [ERROR] GUI build failed
    pause
    exit /b 1
)
echo.
echo [OK] GUI build successful!
echo [Location] dist\AppInstaller.exe
goto end

:build_cli
echo.
echo ========================================
echo   Building CLI version
echo ========================================
echo.
python -m PyInstaller build_cli.spec --clean --noconfirm
if %errorlevel% neq 0 (
    echo [ERROR] CLI build failed
    pause
    exit /b 1
)
echo.
echo [OK] CLI build successful!
echo [Location] dist\AppInstallerCLI.exe
goto end

:build_both
echo.
echo ========================================
echo   Building GUI version
echo ========================================
echo.
python -m PyInstaller build_gui.spec --clean --noconfirm
if %errorlevel% neq 0 (
    echo [ERROR] GUI build failed
    pause
    exit /b 1
)
echo [OK] GUI version built!

echo.
echo ========================================
echo   Building CLI version
echo ========================================
echo.
python -m PyInstaller build_cli.spec --clean --noconfirm
if %errorlevel% neq 0 (
    echo [ERROR] CLI build failed
    pause
    exit /b 1
)
echo [OK] CLI version built!

echo.
echo [OK] Both versions built successfully!
echo [Location] dist\AppInstaller.exe
echo [Location] dist\AppInstallerCLI.exe
goto end

:end
echo.
echo ========================================
echo   Build Complete
echo ========================================
echo.
echo Built files are in dist\ directory
echo.
if exist "dist\AppInstaller.exe" (
    echo GUI version: dist\AppInstaller.exe (%.2f MB)
)
if exist "dist\AppInstallerCLI.exe" (
    echo CLI version: dist\AppInstallerCLI.exe
)
echo.
echo Press any key to exit...
pause >nul

