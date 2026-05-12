# BioAgent Packaging Script
$ProjectDir = "d:\openfang\bioagent"
$Desktop = [Environment]::GetFolderPath("Desktop")
$PackageDir = "$env:TEMP\BioAgent_Package"
$ZipPath = "$Desktop\BioAgent_BAAI2026_Submission.zip"

if (Test-Path $PackageDir) { Remove-Item $PackageDir -Recurse -Force }

New-Item -ItemType Directory -Path "$PackageDir\assets" -Force | Out-Null
New-Item -ItemType Directory -Path "$PackageDir\docs" -Force | Out-Null
New-Item -ItemType Directory -Path "$PackageDir\src" -Force | Out-Null

Copy-Item "$ProjectDir\README.md" "$PackageDir\" -Force
Copy-Item "$ProjectDir\requirements.txt" "$PackageDir\" -Force
Copy-Item "$ProjectDir\main.py" "$PackageDir\" -Force
Get-ChildItem "$ProjectDir\assets\*" -File | ForEach-Object { Copy-Item $_.FullName "$PackageDir\assets\" -Force }
Get-ChildItem "$ProjectDir\docs\*" -File | ForEach-Object { Copy-Item $_.FullName "$PackageDir\docs\" -Force }
Copy-Item "$ProjectDir\src\*" "$PackageDir\src\" -Recurse -Force

$text = "BioAgent Submission Package`nTeam: Yigen Feng, Zhejun Xu, Sihan Feng`nEmail: yigen.feng0707@gmail.com`nGitHub: https://github.com/yigenfeng/bioagent`nSubmit: https://baai.org/l/JHNfn`nDeadline: May 31, 2026"
$text | Out-File -FilePath "$PackageDir\README_Submission.txt" -Encoding UTF8

Compress-Archive -Path "$PackageDir\*" -DestinationPath $ZipPath -Force
Remove-Item $PackageDir -Recurse -Force

Write-Host "Done! ZIP saved to: $ZipPath"
