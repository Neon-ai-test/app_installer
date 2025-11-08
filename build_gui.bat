@echo off
chcp 65001 >nul
echo ========================================
echo   Building GUI Version
echo ========================================
echo.
python -m PyInstaller build_gui.spec --clean --noconfirm
if %errorlevel% equ 0 (
    echo.
    echo [SUCCESS] Build completed!
    echo [Location] dist\AppInstaller.exe
    echo.
    dir dist\AppInstaller.exe
) else (
    echo.
    echo [FAILED] Build failed!
)
echo.
pause

