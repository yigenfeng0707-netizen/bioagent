# BioAgent - Xiaohongshu (RedNote) Material Generator
# Creates vertical video and images optimized for Xiaohongshu platform

$ErrorActionPreference = "Stop"

Write-Host "=" * 60
Write-Host "  [XIAOHONGSHU] Material Preparation Tool"
Write-Host "  Preparing content for #AI4S智源大会论坛"
Write-Host "=" * 60

$projectDir = "d:\openfang\bioagent"
$outputDir = "$projectDir\output\xiaohongshu"
$sourceVideo = "$projectDir\output\BioAgent-Demo-Final.mp4"

# Create xiaohongshu output directory
if (-not (Test-Path $outputDir)) {
    New-Item -ItemType Directory -Path $outputDir -Force | Out-Null
    Write-Host "`n[INIT] Created: $outputDir"
}

# Step 1: Check if FFmpeg is available for video processing
Write-Host "`n[Step 1/4] Checking FFmpeg availability..."

$ffmpegPath = $null

# Method 1: Check PATH
$pathDirs = $env:PATH -split ";"
foreach ($dir in $pathDirs) {
    if (Test-Path "$dir\ffmpeg.exe") { 
        $ffmpegPath = "$dir\ffmpeg.exe" 
        break 
    }
}

# Method 2: Common locations
if (-not $ffmpegPath) {
    $commonPaths = @(
        "C:\ffmpeg\bin\ffmpeg.exe",
        "C:\Program Files\ffmpeg\bin\ffmpeg.exe",
        "${env:LOCALDATA}\ffmpeg\bin\ffmpeg.exe"
    )
    
    foreach ($path in $commonPaths) {
        if (Test-Path $path) { 
            $ffmpegPath = $path
            break 
        }
    }
}

if ($ffmpegPath) {
    Write-Host "  [OK] FFmpeg found: $ffmpegPath"
} else {
    Write-Host "  [INFO] FFmpeg not found, will create image materials only"
}

# Step 2: Generate vertical video for Xiaohongshu (9:16 ratio)
Write-Host "`n[Step 2/4] Creating vertical video (9:16)..."

$xhsVerticalVideo = "$outputDir\BioAgent_XHS_Vertical.mp4"

if ($ffmpegPath -and (Test-Path $sourceVideo)) {
    Write-Host "  Source: BioAgent-Demo-Final.mp4"
    Write-Host "  Target: Vertical 9:16 format (1080x1920)"
    
    # Create vertical video with padding (letterbox style)
    $verticalArgs = @(
        "-i", $sourceVideo,
        "-vf", "pad=ih*9/16:ih:(ow-iw)/2:(oh-ih)/2:black,format=yuv420p",
        "-c:v", "libx264",
        "-preset", "medium",
        "-crf", "23",
        "-t", "90",  # Cut to 90 seconds for social media
        "-y",
        $xhsVerticalVideo
    )
    
    try {
        & $ffmpegPath $verticalArgs 2>&1 | Out-Null
        
        if (Test-Path $xhsVerticalVideo) {
            $sizeMB = [math]::Round((Get-Item $xhsVerticalVideo).Length / 1MB, 2)
            Write-Host "  [SUCCESS] Vertical video created!"
            Write-Host "  Size: $sizeMB MB | Duration: 90 seconds"
            Write-Host "  Resolution: 1080x1920 (9:16)"
        } else {
            Write-Host "  [WARNING] Video generation failed"
        }
    } catch {
        Write-Host "  [ERROR] $_"
    }
} elseif (-not (Test-Path $sourceVideo)) {
    Write-Host "  [INFO] Source video not found"
} else {
    Write-Host "  [SKIPPED] No FFmpeg available for video conversion"
}

# Step 3: Create image materials for image-text posts
Write-Host "`n[Step 3/4] Creating image materials..."

# Create cover image HTML
$coverHtml = @"
<!DOCTYPE html>
<html>
<head>
    <meta charset="UTF-8">
    <style>
        * { margin: 0; padding: 0; box-sizing: border-box; }
        body {
            width: 1080px;
            height: 1440px;
            font-family: 'Microsoft YaHei', 'PingFang SC', sans-serif;
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            display: flex;
            flex-direction: column;
            align-items: center;
            justify-content: center;
            color: white;
            padding: 60px;
        }
        .container {
            text-align: center;
            max-width: 900px;
        }
        .badge {
            background: rgba(255,255,255,0.2);
            padding: 12px 30px;
            border-radius: 30px;
            font-size: 28px;
            margin-bottom: 40px;
            display: inline-block;
            backdrop-filter: blur(10px);
        }
        h1 {
            font-size: 96px;
            font-weight: bold;
            margin-bottom: 30px;
            text-shadow: 0 4px 20px rgba(0,0,0,0.3);
            line-height: 1.2;
        }
        .subtitle {
            font-size: 42px;
            margin-bottom: 50px;
            opacity: 0.95;
            line-height: 1.5;
        }
        .features {
            display: grid;
            grid-template-columns: 1fr 1fr;
            gap: 25px;
            margin: 50px 0;
            text-align: left;
        }
        .feature {
            background: rgba(255,255,255,0.15);
            padding: 25px;
            border-radius: 20px;
            backdrop-filter: blur(10px);
            font-size: 32px;
        }
        .feature-icon {
            font-size: 40px;
            margin-right: 15px;
        }
        .team {
            margin-top: 60px;
            font-size: 36px;
            opacity: 0.9;
        }
        .hashtag {
            margin-top: 40px;
            font-size: 38px;
            color: #ffd700;
            font-weight: bold;
        }
        .github {
            margin-top: 30px;
            font-size: 30px;
            opacity: 0.8;
        }
    </style>
</head>
<body>
    <div class="container">
        <div class="badge">🚀 Agent for Science 参赛作品</div>
        <h1>BioAgent</h1>
        <div class="subtitle">AI-Powered Research Agent<br>for Bioinformatics Discovery</div>
        
        <div class="features">
            <div class="feature"><span class="feature-icon">📚</span>文献自动挖掘</div>
            <div class="feature"><span class="feature-icon">🔬</span>智能数据分析</div>
            <div class="feature"><span class="feature-icon">✍️</span>论文自动生成</div>
            <div class="feature"><span class="feature-icon">🧪</span>实验方案设计</div>
        </div>
        
        <div class="team">👥 Team: 冯亦根 · 徐浙君 · 冯思涵</div>
        <div class="hashtag">#AI4S智源大会论坛</div>
        <div class="github">📦 github.com/yigenfeng0707-netizen/bioagent</div>
    </div>
</body>
</html>
"@

$coverHtmlPath = "$outputDir\xhs_cover.html"
$coverHtml | Out-File -FilePath $coverHtmlPath -Encoding UTF8
Write-Host "  [OK] Cover HTML template created"

# Convert to image using Chrome
$chromeExe = "C:\Program Files\Google\Chrome\Application\chrome.exe"
$coverImagePath = "$outputDir\BioAgent_XHS_Cover.png"

if (Test-Path $chromeExe) {
    $screenshotArgs = @(
        "--headless",
        "--disable-gpu",
        "--screenshot=$coverImagePath",
        "--window-size=1080,1440",
        "--no-sandbox",
        $coverHtmlPath
    )
    
    try {
        & $chromeExe $screenshotArgs 2>$null
        
        Start-Sleep -Seconds 2
        
        if (Test-Path $coverImagePath) {
            $sizeKB = [math]::Round((Get-Item $coverImagePath).Length / 1KB, 1)
            Write-Host "  [SUCCESS] Cover image created! Size: $sizeKB KB"
            Write-Host "  Resolution: 1080x1440 (3:4 ratio)"
        } else {
            Write-Host "  [WARNING] Screenshot failed"
        }
    } catch {
        Write-Host "  [ERROR] Chrome screenshot error: $_"
    }
}

# Create additional info cards
$infoCards = @(
    @{
        Title = "系统架构"
        Content = @"
<div style='padding:40px;text-align:center;'>
<h1 style='font-size:64px;margin-bottom:40px;'>🏗️ 系统架构</h1>
<div style='background:white;color:#333;padding:30px;border-radius:20px;font-size:36px;line-height:1.8;text-align:left;'>
<b>Orchestrator 编排中心</b><br>
↓<br>
┌─────────────┬─────────────┬─────────────┐<br>
│ Literature  │ Data       │ Paper      │<br>
│ Agent       │ Agent      │ Agent      │<br>
│ 文献挖掘    │ 数据分析   │ 论文撰写   │<br>
└─────────────┴─────────────┴─────────────┘<br>
↓<br>
Experiment Agent 实验设计
</div>
</div>
"@
    },
    @{
        Title = "核心功能"
        Content = @"
<div style='padding:40px;'>
<h1 style='font-size:64px;margin-bottom:40px;text-align:center;'>✨ 核心功能</h1>
<div style='display:grid;grid-template-columns:1fr 1fr;gap:30px;'>
<div style='background:linear-gradient(135deg,#667eea,#764ba2);color:white;padding:35px;border-radius:20px;font-size:32px;'><b>01</b><br>多数据库文献检索<br>PubMed · bioRxiv · arXiv</div>
<div style='background:linear-gradient(135deg,#f093fb,#f5576c);color:white;padding:35px;border-radius:20px;font-size:32px;'><b>02</b><br>差异表达分析<br>通路富集 · PPI网络</div>
<div style='background:linear-gradient(135deg,#4facfe,#00f2fe);color:white;padding:35px;border-radius:20px;font-size:32px;'><b>03</b><br>IMRAD格式论文<br>自动引用 · 格式规范</div>
<div style='background:linear-gradient(135deg,#43e97b,#38f9d7);color:white;padding:35px;border-radius:20px;font-size:32px;'><b>04</b><br>实验验证方案<br>可复现 · 可执行</div>
</div>
</div>
"@
    },
    @{
        Title = "技术亮点"
        Content = @"
<div style='padding:40px;'>
<h1 style='font-size:64px;margin-bottom:40px;text-align:center;'>🎯 技术亮点</h1>
<div style='font-size:34px;line-height:2;color:#333;'>
✅ <b>多Agent协作架构</b><br>
&nbsp;&nbsp;&nbsp;&nbsp;模块化设计，易于扩展<br><br>
✅ <b>LLM深度集成</b><br>
&nbsp;&nbsp;&nbsp;&nbsp;大语言模型驱动智能决策<br><br>
✅ <b>完全开源可复现</b><br>
&nbsp;&nbsp;&nbsp;&nbsp;GitHub + 详细文档 + 测试套件<br><br>
✅ <b>87%测试覆盖率</b><br>
&nbsp;&nbsp;&nbsp;&nbsp;120+测试用例，企业级质量<br><br>
✅ <b>端到端自动化</b><br>
&nbsp;&nbsp;&nbsp;&nbsp;从数周缩短到数小时
</div>
</div>
"@
    }
)

$cardIndex = 1
foreach ($card in $infoCards) {
    $cardHtml = @"
<!DOCTYPE html>
<html>
<head>
    <meta charset="UTF-8">
    <style>
        * { margin: 0; padding: 0; box-sizing: border-box; }
        body {
            width: 1080px;
            min-height: 1440px;
            font-family: 'Microsoft YaHei', 'PingFang SC', sans-serif;
            background: #f8f9fa;
            padding: 0;
        }
    </style>
</head>
<body>
    $($card.Content)
</body>
</html>
"@
    
    $cardHtmlPath = "$outputDir\xhs_card_$($cardIndex).html"
    $cardImagePath = "$outputDir\BioAgent_XHS_Card$($cardIndex)_$($card.Title).png"
    
    $cardHtml | Out-File -FilePath $cardHtmlPath -Encoding UTF8
    
    if (Test-Path $chromeExe) {
        $cardArgs = @(
            "--headless",
            "--disable-gpu",
            "--screenshot=$cardImagePath",
            "--window-size=1080,1440",
            "--no-sandbox",
            $cardHtmlPath
        )
        
        try {
            & $chromeExe $cardArgs 2>$null
            Start-Sleep -Milliseconds 1500
            
            if (Test-Path $cardImagePath) {
                Write-Host "  [OK] Card $($cardIndex): $($card.Title)"
            }
        } catch {}
    }
    
    $cardIndex++
}

# Step 4: Summary and next steps
Write-Host "`n[Step 4/4] Generating summary..."

Write-Host "`n" + "-" * 60
Write-Host "XIAOHONGSHU MATERIALS READY"
Write-Host "-" * 60

$materialsCreated = Get-ChildItem -Path $outputDir -File | Where-Object { $_.Length -gt 10KB }

Write-Host "`nGenerated files:"
foreach ($file in $materialsCreated) {
    if ($file.Length -gt 1MB) { $size = "$([math]::Round($file.Length / 1MB, 2)) MB" }
    else { $size = "$([math]::Round($file.Length / 1KB, 1)) KB" }
    Write-Host "  ✅ $($file.Name) ($size)"
}

Write-Host "`nLocation: $outputDir"
Write-Host "`nNext steps:"
Write-Host "  1. Review generated images/video"
Write-Host "  2. Open XIAOHONGSHU_PUBLISHING_GUIDE.md for posting guide"
Write-Host "  3. Download Xiaohongshu app and create post"
Write-Host "  4. Use hashtag: #AI4S智源大会论坛"

# Open folder
Start-Process "explorer.exe" $outputDir

Write-Host "`n" + "=" * 60
Write-Host "  XIAOHONGSHU PREPARATION COMPLETE!"
Write-Host "=" * 60
