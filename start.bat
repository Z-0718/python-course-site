@echo off
chcp 65001 >nul
cd /d "%~dp0"

echo ============================================
echo   Python 程序设计 · 课程网站
echo ============================================

set "PY="
for /f "delims=" %%P in ('where python 2^>nul') do set "PY=%%P"

if not defined PY (
    for /d %%D in ("%LocalAppData%\Programs\Python\Python*") do (
        if exist "%%D\python.exe" set "PY=%%D\python.exe"
    )
)

if not defined PY (
    for /f "delims=" %%P in ('where py 2^>nul') do set "PY=%%P"
)

if not defined PY (
    echo [错误] 没有找到 Python，请先安装 Python 3.10+ 并勾选 Add to PATH。
    pause
    exit /b 1
)

echo 使用解释器：%PY%

if not exist ".venv\Scripts\python.exe" (
    echo [1/3] 正在创建虚拟环境 .venv ...
    "%PY%" -m venv .venv
    if errorlevel 1 (
        echo [错误] 虚拟环境创建失败。
        pause
        exit /b 1
    )
)

call ".venv\Scripts\activate.bat"

echo [2/3] 正在检查依赖 ...
python -c "import flask" >nul 2>nul
if errorlevel 1 (
    echo 正在安装 Flask 与 waitress ...
    python -m pip install -r requirements.txt
    if errorlevel 1 (
        echo [错误] 依赖安装失败，请检查网络或换用国内镜像。
        pause
        exit /b 1
    )
)

echo [3/3] 启动服务：http://127.0.0.1:5000
start "" cmd /c "timeout /t 3 >nul && start http://127.0.0.1:5000"
python run_server.py

echo.
echo 服务已停止。
pause
