@echo off
echo ============================================================
echo   [AUTO] BioAgent GitHub One-Click Push System
echo ============================================================
echo.

cd /d d:\openfang\bioagent

echo [1/3] Preparing repository...
git remote remove origin 2>nul
git remote add origin https://github.com/yigenfeng0707/bioagent.git
echo     Remote set to: https://github.com/yigenfeng0707/bioagent.git
echo.

echo [2/3] Starting automatic push...
echo     This will automatically:
echo       - Create GitHub repository (if not exists)
echo       - Push all 80 files (~17,000 lines of code)
echo       - May open browser for one-time authentication
echo.
echo     Please wait... (2-3 minutes)
echo.

git push -u origin master

if %ERRORLEVEL%==0 (
    echo.
    echo ============================================================
    echo   SUCCESS! CODE PUSHED TO GITHUB AUTOMATICALLY!
    echo.
    echo   Your repository is now live at:
    echo   https://github.com/yigenfeng0707/bioagent
    echo ============================================================
) else (
    echo.
    echo ============================================================
    echo   PUSH FAILED
    echo.
    echo   If you see "Repository not found" error:
    echo   1. Open: https://github.com/new
    echo   2. Name: bioagent
    echo   3. Click: Create repository
    echo   4. Then run this script again
    echo ============================================================
)

pause