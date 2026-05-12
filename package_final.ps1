$ErrorActionPreference = "Continue"
$ProjectDir = "d:\openfang\bioagent"
$OutputDir = "$ProjectDir\output"
$Desktop = [Environment]::GetFolderPath("Desktop")
$PackageDir = "$env:TEMP\BioAgent_Final_Package"

Write-Host "======================================" -ForegroundColor Cyan
Write-Host "  BioAgent Final Packaging" -ForegroundColor Cyan
Write-Host "======================================" -ForegroundColor Cyan
Write-Host ""

# Create output directory
if (!(Test-Path $OutputDir)) {
    New-Item -ItemType Directory -Path $OutputDir -Force | Out-Null
    Write-Host "[OK] Created output directory" -ForegroundColor Green
}

# Create package directory
if (Test-Path $PackageDir) {
    Remove-Item -Path $PackageDir -Recurse -Force
}
New-Item -ItemType Directory -Path $PackageDir -Force | Out-Null

# Copy required files
Write-Host "`nCopying files..." -ForegroundColor Yellow

# 1. Technical Report HTML
if (Test-Path "$ProjectDir\docs\technical_report_final.html") {
    Copy-Item "$ProjectDir\docs\technical_report_final.html" "$PackageDir\technical_report.html" -Force
    Write-Host "[OK] Technical Report HTML" -ForegroundColor Green
} else {
    Write-Host "[FAIL] Technical Report HTML not found!" -ForegroundColor Red
}

# 2. Poster HTML
if (Test-Path "$ProjectDir\assets\poster_pdf.html") {
    Copy-Item "$ProjectDir\assets\poster_pdf.html" "$PackageDir\poster.html" -Force
    Write-Host "[OK] Poster HTML" -ForegroundColor Green
} else {
    Write-Host "[FAIL] Poster HTML not found!" -ForegroundColor Red
}

# 3. Demo HTML
if (Test-Path "$ProjectDir\assets\demo_with_voice.html") {
    Copy-Item "$ProjectDir\assets\demo_with_voice.html" "$PackageDir\demo_presentation.html" -Force
    Write-Host "[OK] Demo Presentation HTML" -ForegroundColor Green
} else {
    Write-Host "[FAIL] Demo Presentation HTML not found!" -ForegroundColor Red
}

# 4. Source code
$SrcDir = "$PackageDir\src"
New-Item -ItemType Directory -Path $SrcDir -Force | Out-Null
Copy-Item "$ProjectDir\src\*" $SrcDir -Recurse -Force
Write-Host "[OK] Source code (src/)" -ForegroundColor Green

# 5. Config files
$Configs = @("README.md", "requirements.txt", "setup.py", "LICENSE")
foreach ($config in $Configs) {
    if (Test-Path "$ProjectDir\$config") {
        Copy-Item "$ProjectDir\$config" $PackageDir -Force
        Write-Host "[OK] $config" -ForegroundColor Green
    }
}

# Create ZIP package
$ZipPath = "$Desktop\BioAgent_BAAI2026_Submission.zip"

if (Test-Path $ZipPath) {
    Remove-Item -Path $ZipPath -Force
}

Write-Host "`nCreating ZIP package..." -ForegroundColor Yellow
Compress-Archive -Path "$PackageDir\*" -DestinationPath $ZipPath -Force

Write-Host "" -ForegroundColor Green
Write-Host "======================================" -ForegroundColor Cyan
Write-Host "  Packaging Complete!" -ForegroundColor Cyan
Write-Host "======================================" -ForegroundColor Cyan
Write-Host ""
Write-Host "ZIP file location:" -ForegroundColor Green
Write-Host $ZipPath -ForegroundColor White
Write-Host ""

# Open package directory
explorer $PackageDir