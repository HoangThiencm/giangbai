<#
.SYNOPSIS
    Đóng gói 1 chạm bản phát hành XepTKBPro.exe (--onedir + certifi) kèm gói .zip & SHA-256 cho Auto Update.
#>
param(
    [string]$Version = "1.0",
    [string]$Changelog = "Phiên bản v1.0: Xếp TKB thông minh (0 lủng lớp, đồng bộ số tiết theo khối, tối đa hóa ngày nghỉ GV), 5 mẫu giao diện, CSDL SQLite theo đợt, kích hoạt bản quyền Online/Offline & tự động cập nhật.",
    [string]$BaseUrl = "https://hoangthiencm.id.vn/downloads/tkb"
)

$ErrorActionPreference = "Stop"
$AppDir = Split-Path -Parent $MyInvocation.MyCommand.Path
Set-Location $AppDir

Write-Host "=== 1. Dong goi XepTKBPro.exe (PyInstaller --onedir + certifi) ===" -ForegroundColor Cyan
Get-Process -Name "XepTKBPro" -ErrorAction SilentlyContinue | Stop-Process -Force
Start-Sleep -Milliseconds 300

python -m PyInstaller `
    --noconfirm `
    --clean `
    --windowed `
    --onedir `
    --name "XepTKBPro" `
    --collect-data certifi `
    --add-data "app_version.json;." `
    --add-data "data\THCS_TranPhu_HK1_2026_2027.tkb.json;data" `
    --hidden-import "docx" `
    --hidden-import "xlsxwriter" `
    --hidden-import "openpyxl" `
    --hidden-import "lxml.etree" `
    --hidden-import "certifi" `
    --paths "." `
    main.py

if ($LASTEXITCODE -ne 0) {
    throw "PyInstaller dong goi that bai (exit code $LASTEXITCODE)."
}

# Đảm bảo bản dữ liệu mẫu nằm sẵn trong dist\XepTKBPro\data\ để mở lần đầu có ngay dữ liệu thực tế
$distDataDir = Join-Path $AppDir "dist\XepTKBPro\data"
New-Item -ItemType Directory -Force -Path $distDataDir | Out-Null
$seedJson = Join-Path $AppDir "data\THCS_TranPhu_HK1_2026_2027.tkb.json"
if (Test-Path $seedJson) {
    Copy-Item -Path $seedJson -Destination (Join-Path $distDataDir "THCS_TranPhu_HK1_2026_2027.tkb.json") -Force
}

Write-Host "=== 2. Nen goi .zip & tinh SHA-256 ===" -ForegroundColor Cyan
$releaseDir = Join-Path $AppDir "release"
New-Item -ItemType Directory -Force -Path $releaseDir | Out-Null

$zipName = "XepTKBPro_v$Version.zip"
$zipPath = Join-Path $releaseDir $zipName
if (Test-Path $zipPath) { Remove-Item -Force $zipPath }

Compress-Archive -Path (Join-Path $AppDir "dist\XepTKBPro\*") -DestinationPath $zipPath -CompressionLevel Optimal
$sha256 = (Get-FileHash -Path $zipPath -Algorithm SHA256).Hash.ToLower()

$meta = [ordered]@{
    app_name     = "Xếp Thời Khóa Biểu Nhà Trường"
    version      = $Version
    release_date = (Get-Date -Format "yyyy-MM-dd")
    download_url = "$($BaseUrl.TrimEnd('/'))/$zipName"
    sha256       = $sha256
    changelog    = $Changelog
}
$jsonText = $meta | ConvertTo-Json -Depth 4
[System.IO.File]::WriteAllText((Join-Path $releaseDir "app_version.json"), $jsonText, [System.Text.UTF8Encoding]::new($false))
[System.IO.File]::WriteAllText((Join-Path $AppDir "app_version.json"), $jsonText, [System.Text.UTF8Encoding]::new($false))

Write-Host ""
Write-Host "HOAN TAT DONG GOI XepTKBPro v$Version!" -ForegroundColor Green
Write-Host "  EXE:    $AppDir\dist\XepTKBPro\XepTKBPro.exe"
Write-Host "  ZIP:    $zipPath"
Write-Host "  JSON:   $releaseDir\app_version.json"
Write-Host "  SHA256: $sha256"
