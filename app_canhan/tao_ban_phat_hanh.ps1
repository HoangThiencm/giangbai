<#
.SYNOPSIS
    Đóng gói 1 chạm bản phát hành (v1.x / v2.0) cho Trợ lý Hoàng Thiên (tên cố định TroLyHoangThien.exe).
#>
param(
    [Parameter(Mandatory = $true)]
    [string]$Version,

    [string]$Changelog = "Cập nhật tính năng mới và tối ưu độ ổn định.",

    [string]$BaseUrl = "https://hoangthiencm.id.vn/downloads/trolyhoangthien",

    [switch]$PublishGitHub,

    [int]$KeepReleases = 2
)

$ErrorActionPreference = "Stop"
$AppDir = Split-Path -Parent $MyInvocation.MyCommand.Path
Set-Location $AppDir

Write-Host "=== 1. Cập nhật APP_VERSION = $Version trong core\config.py ===" -ForegroundColor Cyan
$cfgPath = Join-Path $AppDir "core\config.py"
$cfgText = Get-Content -Path $cfgPath -Raw -Encoding UTF8
$cfgText = [regex]::Replace($cfgText, 'APP_VERSION\s*=\s*"[^"]+"', "APP_VERSION = `"$Version`"")
[System.IO.File]::WriteAllText($cfgPath, $cfgText, [System.Text.UTF8Encoding]::new($false))

Write-Host "=== 2. Đóng gói lại ứng dụng (TroLyHoangThien.exe) ===" -ForegroundColor Cyan
$distExeDir = Join-Path $AppDir "dist\TroLyHoangThien"
Get-Process -Name "TroLyHoangThien","TroLyHoangThien_v1" -ErrorAction SilentlyContinue |
    Where-Object { $_.Path -and $_.Path.StartsWith($distExeDir, [System.StringComparison]::OrdinalIgnoreCase) } |
    Stop-Process -Force -ErrorAction SilentlyContinue
Start-Sleep -Milliseconds 300

$specPath = Join-Path $AppDir "TroLyHoangThien.spec"
if (Test-Path $specPath) {
    python -m PyInstaller --noconfirm "$specPath"
} else {
    python -m PyInstaller --noconfirm --windowed --onedir --name "TroLyHoangThien" --icon "assets\app_icon.ico" --add-data "assets;assets" --add-data "ui\preview_bridge.html;ui" --hidden-import pymupdf --hidden-import docx --hidden-import pptx --hidden-import lxml.etree main.py
}
if ($LASTEXITCODE -ne 0) {
    throw "PyInstaller đóng gói thất bại (exit code $LASTEXITCODE)."
}

Write-Host "=== 3. Nén gói .zip & tính mã SHA-256 ===" -ForegroundColor Cyan
$releaseDir = Join-Path $AppDir "release"
New-Item -ItemType Directory -Force -Path $releaseDir | Out-Null

$zipName = "TroLyHoangThien_v$Version.zip"
$zipPath = Join-Path $releaseDir $zipName
if (Test-Path $zipPath) { Remove-Item -Force $zipPath }

Compress-Archive -Path (Join-Path $AppDir "dist\TroLyHoangThien\*") -DestinationPath $zipPath -CompressionLevel Optimal
$sha256 = (Get-FileHash -Path $zipPath -Algorithm SHA256).Hash.ToLower()

$meta = [ordered]@{
    version      = $Version
    release_date = (Get-Date -Format "yyyy-MM-dd")
    download_url = "$($BaseUrl.TrimEnd('/'))/$zipName"
    sha256       = $sha256
    changelog    = $Changelog
}
$jsonPath = Join-Path $releaseDir "app_version.json"
$jsonText = $meta | ConvertTo-Json -Depth 4
[System.IO.File]::WriteAllText($jsonPath, $jsonText, [System.Text.UTF8Encoding]::new($false))

Write-Host ""
Write-Host "HOÀN TẤT TẠO BẢN PHÁT HÀNH v$Version!" -ForegroundColor Green
Write-Host "  1) Gói ZIP: $zipPath"
Write-Host "  2) JSON Hosting: $jsonPath"
Write-Host "  3) SHA-256: $sha256"

$ghNotes = "$Changelog`n`nSHA256: $sha256"
# Tự động dọn dẹp các file .zip cũ cục bộ trong thư mục release\, chỉ giữ lại $KeepReleases bản mới nhất
$oldLocalZips = Get-ChildItem -Path $releaseDir -Filter "TroLyHoangThien_v*.zip" | Sort-Object LastWriteTime -Descending | Select-Object -Skip $KeepReleases
foreach ($oz in $oldLocalZips) {
    Remove-Item -Path $oz.FullName -Force -ErrorAction SilentlyContinue
}

if ($PublishGitHub) {
    $ghCmd = Get-Command gh -ErrorAction SilentlyContinue
    $ghExe = if ($ghCmd) { $ghCmd.Source } elseif (Test-Path "C:\Program Files\GitHub CLI\gh.exe") { "C:\Program Files\GitHub CLI\gh.exe" } else { "" }
    if ($ghExe) {
        Write-Host "=== 4. Đang đẩy tự động lên GitHub Releases (v$Version) ===" -ForegroundColor Cyan
        & $ghExe release create "v$Version" "$zipPath" --repo "HoangThiencm/giangbai" --title "Trợ lý Hoàng Thiên v$Version" --notes "$ghNotes"
        if ($LASTEXITCODE -eq 0 -and $KeepReleases -gt 0) {
            Write-Host "=== 5. Tự động dọn bản Release cũ của Trợ lý Hoàng Thiên trên GitHub (chỉ giữ lại $KeepReleases bản mới nhất, không đụng các app khác) ===" -ForegroundColor Cyan
            $relJson = & $ghExe release list --repo "HoangThiencm/giangbai" --limit 50 --json tagName,publishedAt | ConvertFrom-Json
            $toDelete = $relJson | Where-Object { $_.tagName -match '^v\d' } | Sort-Object publishedAt -Descending | Select-Object -Skip $KeepReleases
            foreach ($r in $toDelete) {
                Write-Host "  - Xóa bản cũ: $($r.tagName)" -ForegroundColor DarkYellow
                & $ghExe release delete "$($r.tagName)" --repo "HoangThiencm/giangbai" --yes --cleanup-tag
            }
        }
    } else {
        Write-Host "Chưa cài GitHub CLI (gh). Mở trang tạo Release trên GitHub + thư mục release\ để kéo thả tệp .zip..." -ForegroundColor Yellow
        Start-Process "https://github.com/HoangThiencm/giangbai/releases/new?tag=v$Version"
        Start-Process explorer.exe "$releaseDir"
    }
}
