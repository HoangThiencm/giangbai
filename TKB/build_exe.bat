@echo off
cd /d "%~dp0"
echo ============================================================
echo   DONG GOI XepTK_HT v1.0 (PyInstaller + Icon + Certifi)
echo ============================================================
python -m PyInstaller ^
  --noconfirm ^
  --clean ^
  --windowed ^
  --onedir ^
  --name "XepTK_HT" ^
  --icon "assets\app_icon.ico" ^
  --collect-data certifi ^
  --add-data "assets;assets" ^
  --add-data "app_version.json;." ^
  --add-data "data\THCS_TranPhu_HK1_2026_2027.tkb.json;data" ^
  --hidden-import "docx" ^
  --hidden-import "xlsxwriter" ^
  --hidden-import "lxml.etree" ^
  --hidden-import "certifi" ^
  --paths "." ^
  main.py

if errorlevel 1 (
    echo [LOI] Dong goi that bai!
    exit /b 1
)
echo.
echo [OK] Dong goi thanh cong: dist\XepTK_HT\XepTK_HT.exe
