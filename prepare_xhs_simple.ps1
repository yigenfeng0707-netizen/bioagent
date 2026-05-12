# BioAgent - Xiaohongshu Material Generator (Fixed Version)
$ErrorActionPreference = "Stop"

Write-Host "=" * 60
Write-Host "  [XIAOHONGSHU] Material Preparation Tool"
Write-Host "=" * 60

$projectDir = "d:\openfang\bioagent"
$outputDir = "$projectDir\output\xiaohongshu"
$sourceVideo = "$projectDir\output\BioAgent-Demo-Final.mp4"

if (-not (Test-Path $outputDir)) {
    New-Item -ItemType Directory -Path $outputDir -Force | Out-Null
}

Write-Host "`nOutput directory: $outputDir"

# Step 1: Check FFmpeg
Write-Host "`n[1/3] Checking tools..."
$ffmpegPath = $null

$pathDirs = $env:PATH -split ";"
foreach ($dir in $pathDirs) {
    if (Test-Path "$dir\ffmpeg.exe") { 
        $ffmpegPath = "$dir\ffmpeg.exe" 
        break 
    }
}

if ($ffmpegPath) { Write-Host "  [OK] FFmpeg: $ffmpegPath" }
else { Write-Host "  [INFO] No FFmpeg, images only" }

# Step 2: Create cover image
Write-Host "`n[2/3] Creating cover image..."

$coverHtmlContent = @'
<!DOCTYPE html>
<html>
<head>
<meta charset="UTF-8">
<style>
* { margin: 0; padding: 0; box-sizing: border-box; }
body {
    width: 1080px;
    height: 1440px;
    font-family: 'Microsoft YaHei', sans-serif;
    background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
    display: flex;
    flex-direction: column;
    align-items: center;
    justify-content: center;
    color: white;
    padding: 60px;
}
.container { text-align: center; max-width: 900px; }
.badge {
    background: rgba(255,255,255,0.2);
    padding: 12px 30px;
    border-radius: 30px;
    font-size: 28px;
    margin-bottom: 40px;
}
h1 { font-size: 96px; font-weight: bold; margin-bottom: 30px; text-shadow: 0 4px 20px rgba(0,0,0,0.3); }
.subtitle { font-size: 42px; margin-bottom: 50px; opacity: 0.95; line-height: 1.5; }
.features { display: grid; grid-template-columns: 1fr 1fr; gap: 25px; margin: 50px 0; text-align: left; }
.feature { background: rgba(255,255,255,0.15); padding: 25px; border-radius: 20px; font-size: 32px; }
.team { margin-top: 60px; font-size: 36px; opacity: 0.9; }
.hashtag { margin-top: 40px; font-size: 38px; color: #ffd700; font-weight: bold; }
.github { margin-top: 30px; font-size: 30px; opacity: 0.8; }
</style>
</head>
<body>
<div class="container">
<div class="badge">Agent for Science</div>
<h1>BioAgent</h1>
<div class="subtitle">AI-Powered Research Agent<br>for Bioinformatics Discovery</div>
<div class="features">
<div class="feature">Literature Mining</div>
<div class="feature">Data Analysis</div>
<div class="feature">Paper Generation</div>
<div class="feature">Experiment Design</div>
</div>
<div class="team">Team: Feng Yigen | Xu Zhejun | Feng Sihan</div>
<div class="hashtag">#AI4S</div>
<div class="github">github.com/yigenfeng0707-netizen/bioagent</div>
</div>
</body>
</html>
'@

$coverHtmlPath = "$outputDir\xhs_cover.html"
$coverHtmlContent | Out-File -FilePath $coverHtmlPath -Encoding UTF8

$chromeExe = "C:\Program Files\Google\Chrome\Application\chrome.exe"
$coverImagePath = "$outputDir\BioAgent_XHS_Cover.png"

if (Test-Path $chromeExe) {
    Write-Host "  Using Chrome to generate screenshot..."
    
    $screenshotArgs = @(
        "--headless",
        "--disable-gpu",
        "--screenshot=$coverImagePath",
        "--window-size=1080,1440",
        "--no-sandbox",
        $coverHtmlPath
    )
    
    & $chromeExe $screenshotArgs 2>$null
    Start-Sleep -Seconds 2
    
    if (Test-Path $coverImagePath) {
        $sizeKB = [math]::Round((Get-Item $coverImagePath).Length / 1KB, 1)
        Write-Host "  [SUCCESS] Cover image: $sizeKB KB (1080x1440)"
    } else {
        Write-Host "  [WARNING] Screenshot failed"
    }
}

# Step 3: Create vertical video if possible
Write-Host "`n[3/3] Processing video..."

$xhsVideo = "$outputDir\BioAgent_XHS_Vertical.mp4"

if ($ffmpegPath -and (Test-Path $sourceVideo)) {
    Write-Host "  Creating vertical video (9:16)..."
    
    $verticalArgs = @(
        "-i", $sourceVideo,
        "-vf", "pad=ih*9/16:ih:(ow-iw)/2:(oh-ih)/2:black,format=yuv420p",
        "-c:v", "libx264",
        "-t", "90",
        "-y",
        $xhsVideo
    )
    
    & $ffmpegPath $verticalArgs 2>$null
    
    if (Test-Path $xhsVideo) {
        $sizeMB = [math]::Round((Get-Item $xhsVideo).Length / 1MB, 2)
        Write-Host "  [SUCCESS] Vertical video: $sizeMB MB (90s, 9:16)"
    }
} else {
    Write-Host "  [INFO] Video conversion skipped (no FFmpeg or source)"
}

# Summary
Write-Host "`n" + "=" * 60
Write-Host "XIAOHONGSHU MATERIALS COMPLETE"
Write-Host "=" * 60

$files = Get-ChildItem -Path $outputDir -File -ErrorAction SilentlyContinue
Write-Host "`nGenerated files in $outputDir :"
foreach ($f in $files) {
    if ($f.Length -gt 1MB) { $sz = "$([math]::Round($f.Length/1MB,2)) MB" }
    else { $sz = "$([math]::Round($f.Length/1KB,1)) KB" }
    Write-Host "  + $($f.Name) ($sz)"
}

Write-Host "`nNext: Read XIAOHONGSHU_PUBLISHING_GUIDE.md for posting instructions"
Start-Process "explorer.exe" $outputDir
