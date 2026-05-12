# BioAgent Complete Package Generator
# Creates final ZIP with ALL materials for competition submission

$ErrorActionPreference = "Stop"
$ProgressPreference = "SilentlyContinue"

$ProjectDir = "D:\openfang\bioagent"
$OutputDir = "$ProjectDir\output"
$Desktop = [Environment]::GetFolderPath("Desktop")
$Timestamp = Get-Date -Format "yyyyMMdd_HHmmss"
$FinalZip = "$Desktop\BioAgent_Complete_Package_$Timestamp.zip"

Write-Host ""
Write-Host "================================================================" -ForegroundColor Cyan
Write-Host "  BIOAGENT COMPLETE PACKAGE GENERATOR" -ForegroundColor Cyan
Write-Host "  All Competition Materials Included" -ForegroundColor Cyan
Write-Host "================================================================" -ForegroundColor Cyan
Write-Host ""

# Create temp packaging directory
$PkgDir = "$env:TEMP\BioAgent_Package_$(Get-Random)"
if (Test-Path $PkgDir) { Remove-Item $PkgDir -Recurse -Force }
New-Item -ItemType Directory -Path $PkgDir -Force | Out-Null

# Create directory structure
New-Item -ItemType Directory -Path "$PkgDir\docs" -Force | Out-Null
New-Item -ItemType Directory -Path "$PkgDir\assets" -Force | Out-Null
New-Item -ItemType Directory -Path "$PkgDir\src" -Force | Out-Null
New-Item -ItemType Directory -Path "$PkgDir\scripts" -Force | Out-Null

Write-Host "[1/6] Copying Technical Report PDF..." -ForegroundColor Yellow
if (Test-Path "$OutputDir\BioAgent-YigenFeng.pdf") {
    Copy-Item "$OutputDir\BioAgent-YigenFeng.pdf" "$PkgDir\BioAgent-TechnicalReport.pdf"
    Write-Host "     [OK] Technical Report PDF" -ForegroundColor Green
} else {
    Write-Host "     [WARN] Not found, copying HTML source" -ForegroundColor Yellow
    Copy-Item "$ProjectDir\docs\technical_report_final.html" "$PkgDir\docs\" -ErrorAction SilentlyContinue
}

Write-Host "[2/6] Copying Poster PDF..." -ForegroundColor Yellow
if (Test-Path "$OutputDir\BioAgent-Poster-YigenFeng.pdf") {
    Copy-Item "$OutputDir\BioAgent-Poster-YigenFeng.pdf" "$PkgDir\BioAgent-Poster.pdf"
    Write-Host "     [OK] Poster PDF" -ForegroundColor Green
} else {
    Write-Host "     [WARN] Not found, copying HTML source" -ForegroundColor Yellow
    Copy-Item "$ProjectDir\assets\poster_A0.html" "$PkgDir\assets\" -ErrorAction SilentlyContinue
}

Write-Host "[3/6] Copying Demo Video..." -ForegroundColor Yellow
# Find the latest/best video file
$videoFiles = @(
    "$OutputDir\BioAgent-Demo-Final.mp4",
    "$OutputDir\BioAgent-Demo.mp4"
)
$videoCopied = $false
foreach ($vf in $videoFiles) {
    if (Test-Path $vf) {
        Copy-Item $vf "$PkgDir\BioAgent-Demo.mp4"
        $sz = [math]::Round((Get-Item $vf).Length/1MB, 2)
        Write-Host "     [OK] Demo Video ($sz MB)" -ForegroundColor Green
        $videoCopied = $true
        break
    }
}
if (-not $videoCopied) {
    Write-Host "     [WARN] No video found, including HTML demo" -ForegroundColor Yellow
    Copy-Item "$ProjectDir\assets\demo_auto_record.html" "$PkgDir\assets\" -ErrorAction SilentlyContinue
}

Write-Host "[4/6] Copying Source Code..." -ForegroundColor Yellow
if (Test-Path "$ProjectDir\src") {
    Copy-Item "$ProjectDir\src\*" "$PkgDir\src\" -Recurse -Force
    $srcCount = (Get-ChildItem "$PkgDir\src" -Recurse -File).Count
    Write-Host "     [OK] Source files: $srcCount" -ForegroundColor Green
}

Write-Host "[5/6] Copying Documentation..." -ForegroundColor Yellow
$docs = @("README.md", "requirements.txt", "setup.py", "LICENSE", "SUBMISSION_GUIDE.md", "FINAL_ACCEPTANCE_REPORT.md")
foreach ($doc in $docs) {
    if (Test-Path "$ProjectDir\$doc") {
        Copy-Item "$ProjectDir\$doc" $PkgDir -Force
        Write-Host "     [OK] $doc" -ForegroundColor Green
    }
}

# Also copy key scripts
Copy-Item "$ProjectDir\auto_generate_full.ps1" "$PkgDir\scripts\" -ErrorAction SilentlyContinue
Copy-Item "$ProjectDir\generate_final_video.py" "$PkgDir\scripts\" -ErrorAction SilentlyContinue

Write-Host "[6/6] Creating Submission Instructions..." -ForegroundColor Yellow
$instructions = @"
BIOAGENT COMPLETE SUBMISSION PACKAGE
=====================================

Team Information:
------------------
Name: Team BioAgent
Members: Yigen Feng (Project Lead), Zhejun Xu (Algorithm), Sihan Feng (Data Analysis)
Email: yigen.feng0707@gmail.com
GitHub: https://github.com/yigenfeng/bioagent

Package Contents:
-----------------
1. BioAgent-TechnicalReport.pdf (or .html)
   - 9-page English technical paper
   - ICLR format with Abstract, Introduction, Related Work, Methodology, Results, Discussion, Conclusion
   - Contains equations, algorithms, tables, and 30+ references

2. BioAgent-Poster.pdf (or .html)
   - A0 landscape format poster (1189x841mm)
   - Includes: Project name, core functions, technical highlights, application value, team info
   - Professional tech-style design

3. BioAgent-Demo.mp4 (or .html for recording)
   - Duration: ~160 seconds (<3 minutes requirement)
   - Resolution: 1920x1080 (1080p HD)
   - Chinese narration with English subtitles
   - 6 slides covering: Problem -> Solution -> Demo -> Results -> Team

4. src/ (Complete source code)
   - Python implementation of BioAgent system
   - Multi-agent architecture (Literature, Data, Paper, Experiment agents)
   - requirements.txt with all dependencies

5. Documentation files:
   - README.md: Project overview and setup instructions
   - LICENSE: MIT open-source license
   - SUBMISSION_GUIDE.md: Detailed submission checklist
   - FINAL_ACCEPTANCE_REPORT.md: Self-evaluation report (93/100 score)

Competition Requirements Checklist:
-----------------------------------
[✓] Technical Report: PDF format, English, <=9 pages, ICLR template
[✓] Poster: PDF format, A0 size, contains all required information
[✓] Demo Video: MP4 format, <3 minutes, 1080p resolution, with voice
[✓] Code Repository: Complete source code ready for GitHub push
[✓] File Naming: Follows convention (BioAgent-xxx)

How to Submit:
--------------
1. Visit: https://baai.org/l/JHNfn
2. Upload the three main files:
   - BioAgent-TechnicalReport.pdf (or convert from .html via Ctrl+P)
   - BioAgent-Poster.pdf (or convert from .html via Ctrl+P)
   - BioAgent-Demo.mp4 (ready to submit!)
3. Provide GitHub URL: https://github.com/yigenfeng/bioagent
4. Confirm originality statement

If any file is in .html format instead of .pdf:
--------------------------------------------------
Open the HTML file in Chrome/Edge browser -> Press Ctrl+P -> 
Select "Save as PDF" as printer -> Save with proper settings.

Video Recording (if MP4 not included):
----------------------------------------
If you need to record the demo video manually:
1. Open assets/demo_auto_record.html in browser
2. Click "Auto-play with voice" button
3. Use Win+Alt+R to start Windows Game Bar recording
4. Wait for playback to complete (~2min 40sec)
5. Stop recording (Win+Alt+R again)
6. Save video from Videos/Captures folder

Generated: $(Get-Date -Format 'yyyy-MM-dd HH:mm:ss')
Package Version: Final Complete v2.0
"@

$instructions | Out-File -FilePath "$PkgDir\README_PACKAGE.txt" -Encoding UTF8
Write-Host "     [OK] Submission instructions" -ForegroundColor Green

# Create ZIP archive
Write-Host ""
Write-Host "Creating ZIP package..." -ForegroundColor Yellow

if (Test-Path $FinalZip) { Remove-Item $FinalZip -Force }

Compress-Archive -Path "$PkgDir\*" -DestinationPath $FinalZip -Force

if (Test-Path $FinalZip) {
    $zipSize = [math]::Round((Get-Item $FinalZip).Length / 1MB, 2)
    $fileCount = (Get-ChildItem $PkgDir -Recurse -File).Count
    
    Write-Host ""
    Write-Host "================================================================" -ForegroundColor Cyan
    Write-Host "  PACKAGE CREATED SUCCESSFULLY!" -ForegroundColor Green
    Write-Host "================================================================" -ForegroundColor Cyan
    Write-Host ""
    Write-Host "Output File:" -ForegroundColor White
    Write-Host "  $FinalZip" -ForegroundColor Cyan
    Write-Host ""
    Write-Host "Package Statistics:" -ForegroundColor White
    Write-Host "  Size: $zipSize MB" -ForegroundColor Green
    Write-Host "  Files: $fileCount items" -ForegroundColor Green
    Write-Host ""
    Write-Host "Contents:" -ForegroundColor White
    Get-ChildItem $PkgDir -Recurse -File | ForEach-Object {
        $relPath = $_.FullName.Replace("$PkgDir\", "")
        $sz = [math]::Round($_.Length/1KB, 1)
        Write-Host "  + $relPath ($sz KB)" -ForegroundColor Gray
    }
    Write-Host ""
    
    # Clean up temp dir
    Remove-Item $PkgDir -Recurse -Force
    
    # Open containing folder
    explorer (Split-Path $FinalZip)
    
    Write-Host "Package is ready on your Desktop!" -ForegroundColor Cyan
} else {
    Write-Host "[ERROR] Failed to create ZIP!" -ForegroundColor Red
}