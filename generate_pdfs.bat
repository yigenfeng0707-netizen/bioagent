@echo off
echo ====================================
echo BioAgent PDF Generation Helper
echo ====================================
echo.
echo This script will help you generate PDF files for submission.
echo.

echo Step 1: Generating Technical Report PDF
echo Please visit https://www.overleaf.com
echo 1. Create a new project
echo 2. Copy the content from docs\technical_report.tex
echo 3. Compile and download as PDF
echo 4. Save as docs\technical_report.pdf
echo.
pause

echo Step 2: Generating Poster PDF
echo Opening poster.html in browser...
start assets\poster.html
echo.
echo In the browser:
echo 1. Press Ctrl+P
echo 2. Select "Save as PDF" as destination
echo 3. Save as assets\poster.pdf
echo.
pause

echo Step 3: Recording Demo Video
echo Opening demo presentation...
start assets\demo_presentation.html
echo.
echo Use OBS Studio to record:
echo 1. Download from https://obsproject.com/
echo 2. Start recording
echo 3. Click "Auto Play" button in the presentation
echo 4. Stop after 3 minutes
echo 5. Save as assets\demo.mp4
echo.
pause

echo ====================================
echo All materials prepared!
echo ====================================
echo.
echo Next steps:
echo 1. Upload code to GitHub
echo 2. Submit to https://baai.org/l/JHNfn
echo.
pause
