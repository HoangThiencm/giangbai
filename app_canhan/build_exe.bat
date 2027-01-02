@echo off
cd /d "%~dp0"
echo ============================================================
echo   DONG GOI TRO LY HOANG THIEN - VERSION 1.0 (PyInstaller)
echo ============================================================
python -m PyInstaller ^
  --noconfirm ^
  --clean ^
  --windowed ^
  --onedir ^
  --name "TroLyHoangThien_v1" ^
  --icon "assets\app_icon.ico" ^
  --version-file "version_info.txt" ^
  --add-data "assets;assets" ^
  --add-data "ui\preview_bridge.html;ui" ^
  --hidden-import "pymupdf" ^
  --hidden-import "docx" ^
  --hidden-import "pptx" ^
  --hidden-import "lxml.etree" ^
  --paths "." ^
  main.py

if errorlevel 1 (
    echo [LOI] Dong goi that bai!
    pause
    exit /b 1
)
echo.
echo [OK] Dong goi thanh cong: dist\TroLyHoangThien_v1\TroLyHoangThien_v1.exe
pause
