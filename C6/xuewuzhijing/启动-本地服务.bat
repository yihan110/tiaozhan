@echo off
chcp 65001 >nul
cd /d "%~dp0"
echo.
echo   学无止境 ENDLESS - 本地服务启动中...
echo   浏览器打开 http://localhost:8080/
echo.
powershell -NoProfile -ExecutionPolicy Bypass -File "%~dp0serve.ps1"
pause