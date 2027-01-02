@echo off
chcp 65001 >nul
title Tao Ban Phat Hanh Online - Tro Ly Hoang Thien
cd /d "%~dp0"

echo ============================================================
echo   TAO BAN PHAT HANH ONLINE - TRO LY HOANG THIÊN
echo ============================================================
echo.
set /p VER="Nhap so phien ban moi (VD: 1.0.1 hoac 2.0): "
if "%VER%"=="" (
    echo [LOI] Ban chua nhap so phien ban!
    pause
    exit /b 1
)

set /p NOTES="Nhap ghi chu cap nhat (bo trong de dung mac dinh): "
if "%NOTES%"=="" set NOTES=Cap nhat tinh nang moi va toi uu do on dinh.

set /p PUB="Tu dong mo/day len GitHub Releases sau khi dong goi? (Y/N, mac dinh Y): "
if /i "%PUB%"=="N" (
    powershell -NoProfile -ExecutionPolicy Bypass -File "%~dp0tao_ban_phat_hanh.ps1" -Version "%VER%" -Changelog "%NOTES%"
) else (
    powershell -NoProfile -ExecutionPolicy Bypass -File "%~dp0tao_ban_phat_hanh.ps1" -Version "%VER%" -Changelog "%NOTES%" -PublishGitHub
)

echo.
pause
