# BioAgent - Simple PDF Generator using Chrome/Edge
# Direct approach without complex error handling

$ErrorActionPreference = "Continue"

Write-Host "=" * 60
Write-Host "  BioAgent PDF & Video Generator"
Write-Host "=" * 60

$projectDir = "d:\openfang\bioagent"
$outputDir = "$projectDir\output"

if (-not (Test-Path $outputDir)) {
    New-Item -ItemType Directory -Path $outputDir -Force | Out-Null
}

# Function to generate PDF using Chrome
function Generate-PDF {
    param(
        [string]$HtmlPath,
        [string]$PdfPath,
        [string]$PageSize = "A4",
        [string]$Label = "Document"
    )
    
    Write-Host "`nGenerating $Label PDF..."
    Write-Host "  Source: $HtmlPath"
    Write-Host "  Output: $PdfPath"
    Write-Host "  Size: $PageSize"
    
    # Try Chrome first
    $chromeExe = "C:\Program Files\Google\Chrome\Application\chrome.exe"
    $edgeExe = "C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe"
    
    $browser = if (Test-Path $chromeExe) { $chromeExe } elseif (Test-Path $edgeExe) { $edgeExe } else { $null }
    
    if ($browser) {
        $browserName = Split-Path $browser -Leaf
        Write-Host "  Using: $browserName"
        
        # Use Start-Process with headless mode
        $argsList = @(
            "--headless",
            "--disable-gpu",
            "--no-sandbox",
            "--disable-software-rasterizer",
            "--print-to-pdf=`"$PdfPath`"",
            "--no-margins",
            "--page-size=$PageSize",
            "`"$HtmlPath`""
        )
        
        Write-Host "  Command: $browser $($argsList -join ' ')"
        
        try {
            $process = Start-Process -FilePath $browser -ArgumentList $argsList -Wait -PassThru -WindowStyle Hidden
            
            Start-Sleep -Seconds 2
            
            if (Test-Path $PdfPath) {
                $sizeKB = [math]::Round((Get-Item $PdfPath).Length / 1KB, 1)
                Write-Host "  [SUCCESS] PDF created! Size: $sizeKB KB"
                return $true
            } else {
                Write-Host "  [FAILED] PDF not created (exit code: $($process.ExitCode))"
                
                # Try alternative method without --no-margins
                $argsListAlt = @(
                    "--headless",
                    "--disable-gpu",
                    "--print-to-pdf=`"$PdfPath`"",
                    "`"$HtmlPath`""
                )
                
                Write-Host "  Retrying with simplified arguments..."
                $process2 = Start-Process -FilePath $browser -ArgumentList $argsListAlt -Wait -PassThru -WindowStyle Hidden
                
                Start-Sleep -Seconds 2
                
                if (Test-Path $PdfPath) {
                    $sizeKB = [math]::Round((Get-Item $PdfPath).Length / 1KB, 1)
                    Write-Host "  [SUCCESS] PDF created on retry! Size: $sizeKB KB"
                    return $true
                }
                
                return $false
            }
        } catch {
            Write-Host "  [ERROR] $($_.Exception.Message)"
            return $false
        }
    } else {
        Write-Host "  [ERROR] No browser found!"
        return $false
    }
}

# Generate Technical Report PDF
$pdfReport = "$outputDir\BioAgent_Technical_Report.pdf"
$htmlReport = "$projectDir\docs\technical_report_final.html"

$result1 = Generate-PDF -HtmlPath $htmlReport -PdfPath $pdfReport -PageSize "A4" -Label "Technical Report"

# Generate Poster PDF
$pdfPoster = "$outputDir\BioAgent_Poster_A0.pdf"
$htmlPoster = "$projectDir\assets\poster_A0.html"

$result2 = Generate-PDF -HtmlPath $htmlPoster -PdfPath $pdfPoster -PageSize "A0" -Label "Poster A0"

# Check for video generation capabilities
Write-Host "`n" + "-" * 60
Write-Host "Checking for video generation tools..."

$ffmpegAvailable = Get-Command ffmpeg -ErrorAction SilentlyContinue
$pythonAvailable = Get-Command python,py -ErrorAction SilentlyContinue

if ($ffmpegAvailable) {
    Write-Host "[OK] FFmpeg available: $($ffmpegAvailable.Source)"
} else {
    Write-Host "[INFO] FFmpeg not found in PATH"
    
    # Search common locations
    $ffmpegPaths = @(
        "C:\ffmpeg\bin\ffmpeg.exe",
        "C:\Program Files\ffmpeg\bin\ffmpeg.exe",
        "${env:LOCALDATA}\ffmpeg\bin\ffmpeg.exe"
    )
    
    foreach ($path in $ffmpegPaths) {
        if (Test-Path $path) {
            Write-Host "[FOUND] FFmpeg at: $path"
            $ffmpegAvailable = $path
            break
        }
    }
}

if ($pythonAvailable) {
    Write-Host "[OK] Python available: $($pythonAvailable.Source)"
} else {
    Write-Host "[INFO] Python not found in PATH"
}

# Try to generate video if possible
$mp4Video = "$outputDir\BioAgent_Demo.mp4"

if ($ffmpegAvailable) {
    Write-Host "`nGenerating demo video..."
    
    $ffmpegCmd = if ($ffmpegAvailable -is [System.Management.Automation.AliasInfo]) { "ffmpeg" } else { $ffmpegAvailable }
    
    # Create a simple but professional-looking demo video
    $filterComplex = @"
color=c=0x0a0a23:s=1280x720:d=160[bg];
[bg]drawtext=text='BioAgent':fontfile=C\:/Windows/Fonts/arialbd.ttf:fontsize=72:fontcolor=white:x=(w-text_w)/2:y=h*0.20:enable='between(t,0,5)'[t1];
[t1]drawtext=text='AI-Powered Research Agent for Bioinformatics':fontfile=C\:/Windows/Fonts/arial.ttf:fontsize=36:fontcolor=#00d4ff:x=(w-text_w)/2:y=h*0.35:enable='between(t,2,8)'[t2];
[t2]drawtext=text='Agent for Science Competition 2026':fontfile=C\:/Windows/Fonts/arial.ttf:fontsize=28:fontcolor=#00ff88:x=(w-text_w)/2:y=h*0.48:enable='between(t,4,10)'[t3];
[t3]drawtext=text='Team Members:':fontfile=C\:/Windows/Fonts/arial.ttf:fontsize=24:fontcolor=white:x=(w-text_w)/2:y=h*0.60:enable='between(t,6,12)'[t4];
[t4]drawtext=text='Feng Yigen | Xu Zhejun | Feng Sihan':fontfile=C\:/Windows/Fonts/arial.ttf:fontsize=32:fontcolor=#ffcc00:x=(w-text_w)/2:y=h*0.68:enable='between(t,8,14)'[t5];
[t5]drawtext=text='Core Features:':fontfile=C\:/Windows/Fonts/arial.ttf:fontsize=28:fontcolor=white:x=(w-text_w)/2:y=h*0.78:enable='between(t,10,16)'[t6];
[t6]drawtext=text='Multi-Agent Architecture | Automated Analysis | LLM Integration':fontfile=C\:/Windows/Fonts/arial.ttf:fontsize=24:fontcolor=#00d4ff:x=(w-text_w)/2:y=h*0.85:enable='between(t,12,18)'[t7];
[t7]drawtext=text='GitHub: github.com/yigenfeng0707-netizen/bioagent':fontfile=C\:/Windows/Fonts/arial.ttf:fontSize=20:fontcolor=#888888:x=(w-text_w)/2:y=h*0.93:enable='between(t,15,25)'[vout]
"@
    
    $videoArgs = @(
        "-f", "lavfi",
        "-i", "nullsrc=s=1280x720:d=160",
        "-vf", $filterComplex,
        "-c:v", "libx264",
        "-t", "160",
        "-pix_fmt", "yuv420p",
        "-y",
        $mp4Video
    )
    
    try {
        & $ffmpegCmd $videoArgs 2>&1 | Out-Null
        
        if (Test-Path $mp4Video) {
            $sizeMB = [math]::Round((Get-Item $mp4Video).Length / 1MB, 2)
            Write-Host "[SUCCESS] Demo video created: $sizeMB MB (160 seconds)"
        } else {
            Write-Host "[WARNING] Video generation failed"
        }
    } catch {
        Write-Host "[ERROR] Video generation error: $_"
    }
} else {
    Write-Host "`n[INFO] Cannot generate video automatically (FFmpeg required)"
    Write-Host "Creating placeholder file info..."
    
    # Create a text file explaining how to generate video
    $videoInfo = @"
BioAgent Demo Video Generation Instructions
============================================

The demo video could not be generated automatically because FFmpeg is not installed.

To generate the video manually:

1. Install FFmpeg:
   Download from: https://ffmpeg.org/download.html
   Add to system PATH

2. Run the video generation script:
   cd d:\openfang\bioagent
   python generate_final_video.py

3. Or record screen manually:
   - Open assets/demo_with_voice.html in browser
   - Press Win+Alt+R to start screen recording
   - Click the play button
   - Wait for completion (~2min 40sec)
   - Stop recording and save as BioAgent_Demo.mp4

Expected video specifications:
- Format: MP4
- Duration: < 3 minutes (target: 2m 40s)
- Resolution: 1280x720 or higher
- Content: Chinese voice narration with subtitles

Current status: Placeholder only
"@
    
    $videoInfoPath = "$outputDir\VIDEO_GENERATION_INSTRUCTIONS.txt"
    $videoInfo | Out-File -FilePath $videoInfoPath -Encoding UTF8
    Write-Host "[CREATED] Instructions saved to: VIDEO_GENERATION_INSTRUCTIONS.txt"
}

# Summary
Write-Host "`n" + "=" * 60
Write-Host "GENERATION RESULTS SUMMARY"
Write-Host "=" * 60

Write-Host "`nGenerated Files:"
if (Test-Path $pdfReport) { Write-Host "  [OK] Technical Report PDF: $([math]::Round((Get-Item $pdfReport).Length/1KB, 1)) KB" } 
else { Write-Host "  [X] Technical Report PDF: NOT GENERATED" }

if (Test-Path $pdfPoster) { Write-Host "  [OK] Poster A0 PDF: $([math]::Round((Get-Item $pdfPoster).Length/1MB, 2)) MB" }
else { Write-Host "  [X] Poster A0 PDF: NOT GENERATED" }

if (Test-Path $mp4Video) { Write-Host "  [OK] Demo Video MP4: $([math]::Round((Get-Item $mp4Video).Length/1MB, 2)) MB" }
else { Write-Host "  [X] Demo Video MP4: NOT GENERATED (needs FFmpeg)" }

Write-Host "`nAll files location: $outputDir"

# List output directory contents
Write-Host "`nOutput directory contents:"
Get-ChildItem -Path $outputDir | ForEach-Object {
    if ($_.Length -gt 1MB) {
        $size = "$([math]::Round($_.Length/1MB, 2)) MB"
    } else {
        $size = "$([math]::Round($_.Length/1KB, 1)) KB"
    }
    Write-Host "  $($_.Name) ($size)"
}
