@echo off
cd /d "%~dp0"
python -m PyInstaller --noconfirm --clean --windowed --onefile --name "TaoBaiGiangBangAI" --icon "assets\app_icon.ico" --add-data "assets;assets" --paths "." main.py
if errorlevel 1 (
    echo Dong goi that bai!
    pause
    exit /b 1
)
echo Dong goi thanh cong: dist\TaoBaiGiangBangAI.exe
