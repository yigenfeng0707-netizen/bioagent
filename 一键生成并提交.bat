@echo off
chcp 65001 >nul
echo ============================================
echo BioAgent 参赛材料一键生成器
echo ============================================
echo.
echo 正在准备文件...
echo.

:: 设置路径
set PROJECT_DIR=d:\openfang\bioagent
set ASSETS_DIR=%PROJECT_DIR%\assets
set DOCS_DIR=%PROJECT_DIR%\docs
set DESKTOP=%USERPROFILE%\Desktop
set ZIP_NAME=BioAgent_BAAI2026_Submission
set ZIP_PATH=%DESKTOP%\%ZIP_NAME%.zip

echo 步骤 1/4: 打开海报文件用于生成PDF...
echo.
echo 请按照以下步骤操作：
echo 1. 浏览器已打开海报文件
echo 2. 按 Ctrl + P
echo 3. 选择"另存为PDF"
echo 4. 保存到: %ASSETS_DIR%\poster.pdf
echo 5. 完成后按任意键继续...
echo.
start "" "%ASSETS_DIR%\poster_pdf.html"
pause

echo.
echo 步骤 2/4: 打开技术报告文件用于生成PDF...
echo.
echo 请按照以下步骤操作：
echo 1. 浏览器已打开技术报告文件
echo 2. 按 Ctrl + P
echo 3. 选择"另存为PDF"  
echo 4. 保存到: %DOCS_DIR%\technical_report.pdf
echo 5. 完成后按任意键继续...
echo.
start "" "%DOCS_DIR%\technical_report_pdf.html"
pause

echo.
echo 步骤 3/4: 录制Demo视频...
echo.
echo 请按照以下步骤操作：
echo 1. 浏览器已打开演示文稿
echo 2. 使用OBS Studio或剪映录制
echo 3. 点击"自动播放"按钮
echo 4. 朗读底部字幕内容
echo 5. 保存到: %ASSETS_DIR%\demo.mp4
echo 6. 完成后按任意键继续...
echo.
start "" "%ASSETS_DIR%\demo_with_voice.html"
pause

echo.
echo 步骤 4/4: 打包所有文件到桌面...
echo.

:: 创建临时打包目录
set TEMP_DIR=%TEMP%\BioAgent_Package
if exist "%TEMP_DIR%" rd /s /q "%TEMP_DIR%"
mkdir "%TEMP_DIR%"
mkdir "%TEMP_DIR%\assets"
mkdir "%TEMP_DIR%\docs"
mkdir "%TEMP_DIR%\src"

:: 复制文件
echo 正在复制文件...
copy "%PROJECT_DIR%\README.md" "%TEMP_DIR%\" >nul
copy "%PROJECT_DIR%\requirements.txt" "%TEMP_DIR%\" >nul
copy "%ASSETS_DIR%\poster.pdf" "%TEMP_DIR%\assets\" 2>nul
copy "%ASSETS_DIR%\demo.mp4" "%TEMP_DIR%\assets\" 2>nul
copy "%DOCS_DIR%\technical_report.pdf" "%TEMP_DIR%\docs\" 2>nul

:: 复制源代码
xcopy "%PROJECT_DIR%\src" "%TEMP_DIR%\src\" /E /I /Q >nul

:: 创建提交说明文件
echo 比赛提交说明 > "%TEMP_DIR%\提交说明.txt"
echo. >> "%TEMP_DIR%\提交说明.txt"
echo 作品名称: BioAgent >> "%TEMP_DIR%\提交说明.txt"
echo 团队: 冯亦根、徐浙君、冯思涵 >> "%TEMP_DIR%\提交说明.txt"
echo 邮箱: yigen.feng0707@gmail.com >> "%TEMP_DIR%\提交说明.txt"
echo GitHub: https://github.com/yigenfeng/bioagent >> "%TEMP_DIR%\提交说明.txt"
echo. >> "%TEMP_DIR%\提交说明.txt"
echo 包含文件: >> "%TEMP_DIR%\提交说明.txt"
echo - assets/poster.pdf (海报) >> "%TEMP_DIR%\提交说明.txt"
echo - assets/demo.mp4 (演示视频) >> "%TEMP_DIR%\提交说明.txt"
echo - docs/technical_report.pdf (技术报告) >> "%TEMP_DIR%\提交说明.txt"
echo - src/ (完整源代码) >> "%TEMP_DIR%\提交说明.txt"
echo. >> "%TEMP_DIR%\提交说明.txt"
echo 提交地址: https://baai.org/l/JHNfn >> "%TEMP_DIR%\提交说明.txt"

:: 打包为ZIP
echo 正在打包到桌面...
powershell -command "Compress-Archive -Path '%TEMP_DIR%\*' -DestinationPath '%ZIP_PATH%' -Force"

:: 清理临时文件
rd /s /q "%TEMP_DIR%"

echo.
echo ============================================
echo 完成！
echo ============================================
echo.
echo 打包文件已保存到桌面:
echo %ZIP_PATH%
echo.
echo 包含文件清单:
echo   - assets/poster.pdf
echo   - assets/demo.mp4  
echo   - docs/technical_report.pdf
echo   - src/ (源代码)
echo   - README.md
echo   - requirements.txt
echo   - 提交说明.txt
echo.
echo 下一步:
echo 1. 检查ZIP文件内容
echo 2. 访问 https://baai.org/l/JHNfn 提交
echo 3. 截止日期: 2026年5月31日
echo.
pause
