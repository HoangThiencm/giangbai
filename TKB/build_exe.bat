@echo off
cd /d "%~dp0"
echo ============================================================
echo   DONG GOI XEP THOI KHOA BIEU NHA TRUONG PRO v1.0 (PyInstaller)
echo ============================================================
python -m PyInstaller ^
  --noconfirm ^
  --clean ^
  --windowed ^
  --onedir ^
  --name "XepTKBPro" ^
  --collect-data certifi ^
  --add-data "app_version.json;." ^
  --add-data "data\THCS_TranPhu_HK1_2026_2027.tkb.json;data" ^
  --hidden-import "docx" ^
  --hidden-import "xlsxwriter" ^
  --hidden-import "openpyxl" ^
  --hidden-import "lxml.etree" ^
  --hidden-import "certifi" ^
  --paths "." ^
  main.py

if errorlevel 1 (
    echo [LOI] Dong goi that bai!
    exit /b 1
)
echo.
echo [OK] Dong goi thanh cong: dist\XepTKBPro\XepTKBPro.exe
