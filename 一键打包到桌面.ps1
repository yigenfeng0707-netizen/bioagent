# BioAgent 一键打包到桌面
# 此脚本将所有参赛材料打包成ZIP文件保存到桌面

$ErrorActionPreference = "SilentlyContinue"

Write-Host "========================================" -ForegroundColor Cyan
Write-Host "  BioAgent 参赛材料打包工具" -ForegroundColor Cyan
Write-Host "========================================" -ForegroundColor Cyan
Write-Host ""

$ProjectDir = "d:\openfang\bioagent"
$Desktop = [Environment]::GetFolderPath("Desktop")
$PackageDir = Join-Path $env:TEMP "BioAgent_Package"
$ZipPath = Join-Path $Desktop "BioAgent_BAAI2026_Submission.zip"

# 清理旧打包目录
if (Test-Path $PackageDir) {
    Remove-Item $PackageDir -Recurse -Force
}

# 创建打包目录结构
Write-Host "[1/6] 创建打包目录..." -ForegroundColor Yellow
New-Item -ItemType Directory -Path $PackageDir -Force | Out-Null
New-Item -ItemType Directory -Path "$PackageDir\assets" -Force | Out-Null
New-Item -ItemType Directory -Path "$PackageDir\docs" -Force | Out-Null
New-Item -ItemType Directory -Path "$PackageDir\src" -Force | Out-Null
New-Item -ItemType Directory -Path "$PackageDir\scripts" -Force | Out-Null

# 复制核心文件
Write-Host "[2/6] 复制核心文件..." -ForegroundColor Yellow
Copy-Item "$ProjectDir\README.md" "$PackageDir\" -Force
Copy-Item "$ProjectDir\requirements.txt" "$PackageDir\" -Force
Copy-Item "$ProjectDir\setup.py" "$PackageDir\" -Force
Copy-Item "$ProjectDir\main.py" "$PackageDir\" -Force

# 复制资源文件
Write-Host "[3/6] 复制资源文件..." -ForegroundColor Yellow
Get-ChildItem "$ProjectDir\assets\*" -File | ForEach-Object {
    Copy-Item $_.FullName "$PackageDir\assets\" -Force
}

# 复制文档
Write-Host "[4/6] 复制文档文件..." -ForegroundColor Yellow
Get-ChildItem "$ProjectDir\docs\*" -File | ForEach-Object {
    Copy-Item $_.FullName "$PackageDir\docs\" -Force
}

# 复制源代码
Write-Host "[5/6] 复制源代码..." -ForegroundColor Yellow
Copy-Item "$ProjectDir\src\*" "$PackageDir\src\" -Recurse -Force

# 创建提交说明
Write-Host "[6/6] 创建提交说明..." -ForegroundColor Yellow
$SubmissionNote = @"
========================================
BioAgent 参赛提交说明
========================================

【作品信息】
作品名称: BioAgent: An Autonomous AI Research Agent for Automated Bioinformatics Discovery
团队名称: Team BioAgent
团队成员: 冯亦根 (Yigen Feng), 徐浙君 (Zhejun Xu), 冯思涵 (Sihan Feng)
联系邮箱: yigen.feng0707@gmail.com
GitHub仓库: https://github.com/yigenfeng/bioagent

【提交材料清单】
1. assets/poster.pdf          - 海报（单页PDF，包含作品名称、核心功能、技术亮点、应用价值、团队信息）
2. assets/demo.mp4            - Demo视频（<3分钟，带中文语音讲解）
3. docs/technical_report.pdf  - 技术报告（英文，ICLR模板，≤9页）
4. src/                       - 完整源代码（6个Agent模块）
5. README.md                  - 项目说明文档
6. requirements.txt           - Python依赖列表

【比赛提交信息】
提交地址: https://baai.org/l/JHNfn
截止日期: 2026年5月31日
官方邮箱: yzbai@baai.ac.cn

【作品简介】
BioAgent is an autonomous AI research agent that automates the entire bioinformatics 
research workflow from literature review to paper generation. It integrates large 
language models with domain-specific bioinformatics tools to perform literature mining, 
data analysis, and academic paper generation.

【核心科研应用与价值】
1. 自动化文献检索（PubMed, bioRxiv, arXiv）
2. 自动数据分析（差异表达、通路富集、网络分析）
3. 自动生成学术论文（IMRAD格式）
4. 实验方案设计
5. 研究周期从数周缩短到数小时
6. 100%可复现，开源且免费

【提交步骤】
1. 访问 https://baai.org/l/JHNfn
2. 填写团队信息
3. 上传poster.pdf、technical_report.pdf、demo.mp4
4. 提交GitHub仓库链接
5. 提交作品简介

========================================
预祝夺冠！🏆
========================================
"@

$SubmissionNote | Out-File -FilePath "$PackageDir\提交说明.txt" -Encoding UTF8

# 打包为ZIP
Write-Host ""
Write-Host "正在打包到桌面..." -ForegroundColor Yellow
Compress-Archive -Path "$PackageDir\*" -DestinationPath $ZipPath -Force

# 清理临时目录
Remove-Item $PackageDir -Recurse -Force

# 显示结果
Write-Host ""
Write-Host "========================================" -ForegroundColor Green
Write-Host "  ✅ 打包完成！" -ForegroundColor Green
Write-Host "========================================" -ForegroundColor Green
Write-Host ""
Write-Host "ZIP文件已保存到桌面:" -ForegroundColor White
Write-Host "$ZipPath" -ForegroundColor Cyan
Write-Host ""
Write-Host "文件大小: $([math]::Round((Get-Item $ZipPath).Length / 1MB, 2)) MB" -ForegroundColor White
Write-Host ""
Write-Host "包含文件:" -ForegroundColor White
Write-Host "  📄 assets/poster.pdf (海报)" -ForegroundColor Gray
Write-Host "  📄 assets/demo.mp4 (演示视频)" -ForegroundColor Gray
Write-Host "  📄 docs/technical_report.pdf (技术报告)" -ForegroundColor Gray
Write-Host "  💻 src/ (完整源代码)" -ForegroundColor Gray
Write-Host "  📖 README.md" -ForegroundColor Gray
Write-Host "  📝 提交说明.txt" -ForegroundColor Gray
Write-Host ""
Write-Host "下一步:" -ForegroundColor Yellow
Write-Host "  1. 检查ZIP文件内容" -ForegroundColor Gray
Write-Host "  2. 访问 https://baai.org/l/JHNfn 提交" -ForegroundColor Gray
Write-Host "  3. 截止日期: 2026年5月31日" -ForegroundColor Gray
Write-Host ""
Write-Host "按任意键退出..." -ForegroundColor Gray
$null = $Host.UI.RawUI.ReadKey("NoEcho,IncludeKeyDown")
