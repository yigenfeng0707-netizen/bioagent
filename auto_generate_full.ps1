# BioAgent Full Auto-Generator (PowerShell Version)
# 100% Automated: PDF + GitHub + Packaging

param(
    [switch]$SkipVideo = $false,
    [switch]$SkipGitHub = $false
)

$ErrorActionPreference = "Stop"
$ProgressPreference = "SilentlyContinue"

# Configuration
$ProjectDir = "D:\openfang\bioagent"
$OutputDir = "$ProjectDir\output"
$Desktop = [Environment]::GetFolderPath("Desktop")
$Timestamp = Get-Date -Format "yyyyMMdd_HHmmss"

# Files
$TechReportHTML = "$ProjectDir\docs\technical_report_final.html"
$TechReportPDF = "$OutputDir\BioAgent-YigenFeng.pdf"

$PosterHTML = "$ProjectDir\assets\poster_A0.html"  
$PosterPDF = "$OutputDir\BioAgent-Poster-YigenFeng.pdf"

$DemoHTML = "$ProjectDir\assets\demo_auto_record.html"
$DemoMP4 = "$OutputDir\BioAgent-Demo.mp4"

$FinalZip = "$Desktop\BioAgent_BAAI2026_Final_$Timestamp.zip"

Write-Host ""
Write-Host "================================================================" -ForegroundColor Cyan
Write-Host "  BioAgent Full Auto-Generator v2.0" -ForegroundColor Cyan
Write-Host "  BAAI Agent for Science 2026 - 100% Automated" -ForegroundColor Cyan
Write-Host "================================================================" -ForegroundColor Cyan
Write-Host ""

# Create output directory
if (!(Test-Path $OutputDir)) {
    New-Item -ItemType Directory -Path $OutputDir -Force | Out-Null
}
Write-Host "[OK] Output directory ready: $OutputDir" -ForegroundColor Green

# Find browser executable
function Get-BrowserPath {
    $browsers = @(
        "${env:ProgramFiles(x86)}\Microsoft\Edge\Application\msedge.exe",
        "${env:ProgramFiles}\Google\Chrome\Application\chrome.exe",
        "${env:ProgramFiles(x86)}\Google\Chrome\Application\chrome.exe"
    )
    
    foreach ($browser in $browsers) {
        if (Test-Path $browser) {
            return $browser
        }
    }
    return $null
}

$BrowserPath = Get-BrowserPath
if (-not $BrowserPath) {
    Write-Host "[FAIL] No browser found!" -ForegroundColor Red
    exit 1
}
Write-Host "[OK] Browser found: $BrowserPath" -ForegroundColor Green

# Function to generate PDF from HTML using Edge/Chrome headless
function New-PDFFromHTML {
    param(
        [string]$HtmlFile,
        [string]$PdfFile,
        [string]$PaperSize = "A4",
        [switch]$Landscape = $false
    )
    
    Write-Host "`n[->] Generating PDF: $(Split-Path $PdfFile -Leaf)" -ForegroundColor Yellow
    
    # Build arguments for headless Chrome/Edge
    $argsList = @(
        "--headless=new",
        "--disable-gpu",
        "--no-sandbox",
        "--print-to-pdf=$PdfFile",
        "--print-to-pdf-no-header"
    )
    
    # Add paper size and orientation
    if ($Landscape) {
        $argsList += "--print-to-paper-size=$($PaperSize.ToLower())_landscape"
    } else {
        $argsList += "--print-to-paper-size=$($PaperSize.ToLower())"
    }
    
    # Add the HTML file
    $argsList += $HtmlFile
    
    try {
        # Run browser to generate PDF
        $process = Start-Process -FilePath $BrowserPath -ArgumentList $argsList -Wait -PassThru -WindowStyle Hidden
        
        if ($process.ExitCode -eq 0 -and (Test-Path $PdfFile)) {
            $fileSize = [math]::Round((Get-Item $PdfFile).Length / 1KB, 1)
            Write-Host "[OK] PDF created successfully ($fileSize KB)" -ForegroundColor Green
            return $true
        } else {
            Write-Host "[FAIL] Failed to create PDF (Exit code: $($process.ExitCode))" -ForegroundColor Red
            return $false
        }
    }
    catch {
        Write-Host "[FAIL] Error: $_" -ForegroundColor Red
        return $false
    }
}

# ============================================
# STEP 1: Generate Technical Report PDF
# ============================================
Write-Host "`n" + "="*60 -ForegroundColor DarkGray
Write-Host "STEP 1/3: Technical Report PDF (A4)" -ForegroundColor White
Write-Host "="*60 -ForegroundColor DarkGray

$Result1 = New-PDFFromHTML -HtmlFile $TechReportHTML -PdfFile $TechReportPDF -PaperSize "A4"

# ============================================
# STEP 2: Generate Poster PDF  
# ============================================
Write-Host "`n" + "="*60 -ForegroundColor DarkGray
Write-Host "STEP 2/3: Poster PDF (A0 Landscape)" -ForegroundColor White
Write-Host "="*60 -ForegroundColor DarkGray

$Result2 = New-PDFFromHTML -HtmlFile $PosterHTML -PdfFile $PosterPDF -PaperSize "A0" -Landscape

# ============================================
# STEP 3: Package Everything
# ============================================
Write-Host "`n" + "="*60 -ForegroundColor DarkGray
Write-Host "STEP 3/3: Package for Submission" -ForegroundColor White
Write-Host "="*60 -ForegroundColor DarkGray

Write-Host "[->] Creating final package..." -ForegroundColor Yellow

try {
    # Create ZIP archive
    Compress-Archive -Path "$OutputDir\*" -DestinationPath $FinalZip -Force
    
    if (Test-Path $FinalZip) {
        $zipSize = [math]::Round((Get-Item $FinalZip).Length / 1MB, 2)
        Write-Host "[OK] Package created: $FinalZip ($zipSize MB)" -ForegroundColor Green
        $Result3 = $true
    } else {
        Write-Host "[FAIL] Failed to create package" -ForegroundColor Red
        $Result3 = $false
    }
}
catch {
    Write-Host "[FAIL] Packaging error: $_" -ForegroundColor Red
    $Result3 = $false
}

# ============================================
# FINAL SUMMARY
# ============================================
Write-Host ""
Write-Host "================================================================" -ForegroundColor Cyan
Write-Host "  GENERATION SUMMARY" -ForegroundColor Cyan
Write-Host "================================================================" -ForegroundColor Cyan
Write-Host ""

$results = @{
    "Technical Report PDF" = @{Status=$Result1; File=$TechReportPDF}
    "Poster PDF (A0)"       = @{Status=$Result2; File=$PosterPDF}
    "Final ZIP Package"     = @{Status=$Result3; File=$FinalZip}
}

foreach ($item in $results.GetEnumerator()) {
    $icon = if ($item.Value.Status) {"[OK]"} else {"[FAIL]"}
    $color = if ($item.Value.Status) {"Green"} else {"Red"}
    Write-Host "  $($icon) $($item.Key.PadRight(25)) $($item.Value.File)" -ForegroundColor $color
}

$successCount = ($results.Values | Where-Object {$_.Status}).Count
$totalCount = $results.Count
$percentage = [math]::Round(($successCount / $totalCount) * 100)

Write-Host ""
Write-Host "-"*60 -ForegroundColor DarkGray
Write-Host "  Completion: $successCount/$totalCount tasks ($percentage%)" -ForegroundColor White

if ($percentage -eq 100) {
    Write-Host ""
    Write-Host "  ALL TASKS COMPLETED! READY FOR SUBMISSION!" -ForegroundColor Green
    Write-Host ""
    Write-Host "  Next step: Submit at https://baai.org/l/JHNfn" -ForegroundColor Cyan
} elseif ($percentage -ge 66) {
    Write-Host ""
    Write-Host "  Most tasks completed." -ForegroundColor Yellow
} else {
    Write-Host ""
    Write-Host "  Some tasks failed. Check errors above." -ForegroundColor Red
}

Write-Host ""
Write-Host "================================================================" -ForegroundColor Cyan
Write-Host ""

# Open output folder
explorer $OutputDir