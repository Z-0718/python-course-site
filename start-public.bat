@echo off
chcp 65001 >nul
cd /d "%~dp0"

echo ============================================================
echo   Public preview tunnel (temporary)
echo   1. Keep this window open
echo   2. Copy the https://... URL printed below
echo   3. Share that URL with your teacher
echo ============================================================
echo.

ssh -o StrictHostKeyChecking=accept-new -R 80:localhost:5000 nokey@localhost.run

echo.
echo Tunnel closed.
pause
