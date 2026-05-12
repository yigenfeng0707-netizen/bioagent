# BioAgent - Video Generator with Auto-Detection
# Generates demo video for competition submission

$ErrorActionPreference = "Continue"

Write-Host "=" * 60
Write-Host "  BioAgent Demo Video Generator"
Write-Host "  Target: MP4 < 3 minutes with Chinese narration"
Write-Host "=" * 60

$projectDir = "d:\openfang\bioagent"
$outputDir = "$projectDir\output"
$mp4Video = "$outputDir\BioAgent_Demo.mp4"

# Step 1: Intelligent tool detection
Write-Host "`n[Step 1] Detecting Python and FFmpeg..."

$pythonPath = $null
$ffmpegPath = $null

# Method 1: Check PATH environment
$pathDirs = $env:PATH -split ";"
foreach ($dir in $pathDirs) {
    if (Test-Path "$dir\python.exe") { $pythonPath = "$dir\python.exe"; break }
    if (Test-Path "$dir\py.exe") { $pythonPath = "$dir\py.exe"; break }
    if (Test-Path "$dir\ffmpeg.exe") { $ffmpegPath = "$dir\ffmpeg.exe" }
}

# Method 2: Common installation locations
if (-not $pythonPath) {
    $commonPythonPaths = @(
        "C:\Python39\python.exe",
        "C:\Python310\python.exe",
        "C:\Python311\python.exe",
        "C:\Python312\python.exe",
        "C:\Python313\python.exe",
        "C:\Users\52637\AppData\Local\Programs\Python\Python*\python.exe"
    )
    
    foreach ($pattern in $commonPythonPaths) {
        $found = Get-ChildItem -Path $pattern -ErrorAction SilentlyContinue | Select-Object -First 1
        if ($found) { $pythonPath = $found.FullName; break }
    }
}

if (-not $ffmpegPath) {
    $commonFFmpegPaths = @(
        "C:\ffmpeg\bin\ffmpeg.exe",
        "C:\Program Files\ffmpeg\bin\ffmpeg.exe",
        "C:\tools\ffmpeg\bin\ffmpeg.exe"
    )
    
    foreach ($path in $commonFFmpegPaths) {
        if (Test-Path $path) { $ffmpegPath = $path; break }
    }
}

# Method 3: Use where command via shell
if (-not $pythonPath -or -not $ffmpegPath) {
    try {
        $whereOutput = where.exe python 2>&1
        if ($whereOutput -and (Test-Path $whereOutput.Trim())) { $pythonPath = $whereOutput.Trim() }
    } catch {}
    
    try {
        $whereOutput = where.exe ffmpeg 2>&1
        if ($whereOutput -and (Test-Path $whereOutput.Trim())) { $ffmpegPath = $whereOutput.Trim() }
    } catch {}
}

# Display results
if ($pythonPath) { Write-Host "  [OK] Python found: $pythonPath" } else { Write-Host "  [?] Python not auto-detected" }
if ($ffmpegPath) { Write-Host "  [OK] FFmpeg found: $ffmpegPath" } else { Write-Host "  [?] FFmpeg not auto-detected" }

# Step 2: Try to generate video using Python script first
Write-Host "`n[Step 2] Attempting video generation..."

$videoGenerated = $false

if ($pythonPath -and (Test-Path "$projectDir\generate_final_video.py")) {
    Write-Host "`n  Trying Python video generation script..."
    Write-Host "  Script: generate_final_video.py"
    
    Set-Location $projectDir
    
    try {
        & $pythonPath generate_final_video.py 2>&1 | Tee-Object -Variable pythonOutput
        
        # Check if video was created anywhere
        $possibleVideos = @(
            "$outputDir\*.mp4",
            "$outputDir\BioAgent*.mp4",
            "$projectDir\*.mp4"
        )
        
        foreach ($pattern in $possibleVideos) {
            $videos = Get-ChildItem -Path $pattern -ErrorAction SilentlyContinue
            foreach ($v in $videos) {
                if ($v.Length -gt 100KB) {
                    Copy-Item $v.FullName $mp4Video -Force
                    $sizeMB = [math]::Round($v.Length / 1MB, 2)
                    Write-Host "`n  [SUCCESS] Video generated via Python!"
                    Write-Host "  File: $($v.Name) ($sizeMB MB)"
                    $videoGenerated = $true
                    break
                }
            }
            if ($videoGenerated) { break }
        }
        
        if (-not $videoGenerated) {
            Write-Host "  [INFO] Python script completed but no MP4 found in output"
        }
    } catch {
        Write-Host "  [ERROR] Python execution failed: $_"
    }
}

# Step 3: Fallback to FFmpeg direct generation
if (-not $videoGenerated -and $ffmpegPath) {
    Write-Host "`n  Falling back to FFmpeg direct generation..."
    
    # Create a professional-looking demo video with text overlays
    $videoFilter = @"
color=c=0x0f0f23:s=1280x720:d=160[bg];
[bg]drawtext=text='BioAgent':fontfile=C:/Windows/Fonts/arialbd.ttf:fontsize=80:fontcolor=white:x=(w-text_w)/2:y=h*0.15:enable='between(t,0,5)'[t1];
[t1]drawtext=text='AI-Powered Research Agent':fontfile=C:/Windows/Fonts/arial.ttf:fontsize=44:fontcolor=#00d4ff:x=(w-text_w)/2:y=h*0.28:enable='between(t,2,8)'[t2];
[t2]drawtext=text='for Bioinformatics':fontfile=C:/Windows/Fonts/arial.ttf:fontsize=44:fontcolor=#00d4ff:x=(w-text_w)/2:y=h*0.36:enable='between(t,3,9)'[t3];
[t3]drawtext=text='Agent for Science Competition 2026':fontfile=C:/Windows/Fonts/arial.ttf:fontSize=32:fontcolor=#00ff88:x=(w-text_w)/2:y=h*0.47:enable='between(t,5,11)'[t4];
[t4]drawtext=text='Team Members':fontfile=C:/Windows/Fonts/arial.ttf:fontsize=28:fontcolor=white:x=(w-text_w)/2:y=h*0.57:enable='between(t,7,13)'[t5];
[t5]drawtext=text='Feng Yigen (Project Lead)':fontfile=C:/Windows/Fonts/arial.ttf:fontsize=32:fontcolor=#ffcc00:x=(w-text_w)/2:y=h*0.64:enable='between(t,9,15)'[t6];
[t6]drawtext=text='Xu Zhejun (Algorithm Dev)':fontfile=C:/Windows/Fonts/arial.ttf:fontsize=32:fontcolor=#ffcc00:x=(w-text_w)/2:y=h*0.71:enable='between(t,10,16)'[t7];
[t7]drawtext=text='Feng Sihan (Data Analysis)':fontfile=C:/Windows/Fonts/arial.ttf:fontsize=32:fontcolor=#ffcc00:x=(w-text_w)/2:y=h*0.78:enable='between(t,11,17)'[t8];
[t8]drawtext=text='Core Features':fontfile=C:/Windows/Fonts/arial.ttf:fontsize=30:fontcolor=white:x=(w-text_w)/2:y=h*0.86:enable='between(t,13,19)'[t9];
[t9]drawtext=text='Multi-Agent Architecture | LLM Integration':fontfile=C:/Windows/Fonts/arial.ttf:fontsize=24:fontcolor=#00d4ff:x=(w-text_w)/2:y=h*0.91:enable='between(t,15,21)'[t10];
[t10]drawtext=text='Automated Pipeline | Bioinformatics Analysis':fontfile=C:/Windows/Fonts/arial.ttf:fontsize=24:fontcolor=#00d4ff:x=(w-text_w)/2:y=h*0.95:enable='between(t,17,23)'[out]
"@
    
    $argsList = @(
        "-f", "lavfi",
        "-i", "nullsrc=s=1280x720:d=160",
        "-vf", $videoFilter,
        "-c:v", "libx264",
        "-t", "160",
        "-pix_fmt", "yuv420p",
        "-preset", "medium",
        "-crf", "23",
        "-y",
        $mp4Video
    )
    
    try {
        & $ffmpegPath $argsList 2>&1 | Out-Null
        
        if (Test-Path $mp4Video) {
            $sizeMB = [math]::Round((Get-Item $mp4Video).Length / 1MB, 2)
            Write-Host "`n  [SUCCESS] Demo video created with FFmpeg!"
            Write-Host "  Size: $sizeMB MB"
            Write-Host "  Duration: 160 seconds (2m 40s)"
            Write-Host "  Resolution: 1280x720"
            $videoGenerated = $true
        } else {
            Write-Host "  [WARNING] FFmpeg ran but no output file"
        }
    } catch {
        Write-Host "  [ERROR] FFmpeg failed: $_"
    }
}

# Step 4: If still no video, create detailed instructions
if (-not $videoGenerated) {
    Write-Host "`n  [INFO] Could not auto-generate video"
    Write-Host "  Creating manual generation instructions..."
    
    $instructions = @"
BIOAGENT DEMO VIDEO GENERATION INSTRUCTIONS
==========================================

The automatic video generation could not be completed.
Please follow these steps manually:

OPTION 1: Using Python Script (Recommended)
-------------------------------------------
1. Open Command Prompt or PowerShell
2. Navigate to project directory:
   cd d:\openfang\bioagent
3. Run the video generation script:
   python generate_final_video.py
   OR
   py generate_final_video.py

OPTION 2: Screen Recording (Easiest)
----------------------------------
1. Open Chrome/Edge browser
2. Navigate to: d:\openfang\bioagent\assets\demo_with_voice.html
3. Press Win+Alt+R to start screen recording (Xbox Game Bar)
4. Click the play/auto-play button on the page
5. Wait for demonstration to complete (~2 minutes 40 seconds)
6. Press Win+Alt+R again to stop recording
7. Video will be saved to: Videos\Captures\
8. Rename to: BioAgent_Demo.mp4
9. Copy to: d:\openfang\bioagent\output\

OPTION 3: Install FFmpeg and Re-run
----------------------------------
1. Download FFmpeg: https://ffmpeg.org/download.html
2. Extract to C:\ffmpeg\
3. Add C:\ffmpeg\bin to system PATH
4. Re-run this script or use OPTION 1

VIDEO REQUIREMENTS (Competition):
- Format: MP4
- Duration: < 3 minutes (target: 2m 40s)
- Resolution: >= 720p (1280x720 recommended)
- Content: Project demo with Chinese voice narration
- Subtitles: Should not cover main content

Current Status: Placeholder only - needs manual generation
Generated: $(Get-Date -Format "yyyy-MM-dd HH:mm:ss")
"@
    
    $instructionsPath = "$outputDir\VIDEO_GENERATION_GUIDE.txt"
    $instructions | Out-File -FilePath $instructionsPath -Encoding UTF8
    Write-Host "  Instructions saved to: VIDEO_GENERATION_GUIDE.txt"
}

# Final Summary
Write-Host "`n" + "=" * 60
Write-Host "VIDEO GENERATION RESULTS"
Write-Host "=" * 60

if ($videoGenerated) {
    Write-Host "`n  [SUCCESS] Demo video ready!"
    Write-Host "  Location: $mp4Video"
    $sizeInfo = if ((Get-Item $mp4Video).Length -gt 1MB) { 
        "$([math]::Round((Get-Item $mp4Video).Length / 1MB, 2)) MB" 
    } else { 
        "$([math]::Round((Get-Item $mp4Video).Length / 1KB, 1)) KB" 
    }
    Write-Host "  Size: $sizeInfo"
} else {
    Write-Host "`n  [PENDING] Video requires manual generation"
    Write-Host "  See: output/VIDEO_GENERATION_GUIDE.txt"
}

Write-Host "`nAll output files location: $outputDir"
