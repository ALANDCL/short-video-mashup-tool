@echo off
title Mashup Tool Launcher

set "PY=C:\Users\11833\.workbuddy\binaries\python\versions\3.13.12\python.exe"
set "NPM=C:\Users\11833\.workbuddy\binaries\node\versions\22.22.2\npm.cmd"
set "ROOT=D:\AI混剪工具测试\short-video-mashup-tool"

echo ========================================
echo   短视频混剪工具 - 一键启动
echo ========================================

netstat -ano | findstr ":18000" | findstr LISTENING >nul
if %errorlevel%==0 goto backend_ok
echo [启动] 后端服务...
start "mashup-backend" /min /d "%ROOT%\backend" "%PY%" main.py
goto backend_done
:backend_ok
echo [跳过] 后端已在运行
:backend_done

netstat -ano | findstr ":5173" | findstr LISTENING >nul
if %errorlevel%==0 goto frontend_ok
echo [启动] 前端服务...
start "mashup-frontend" /min cmd /c "cd /d %ROOT% && %NPM% run dev"
goto frontend_done
:frontend_ok
echo [跳过] 前端已在运行
:frontend_done

echo.
echo 等待服务就绪...
ping -n 7 127.0.0.1 >nul
start "" "http://localhost:5173/"
echo.
echo 完成! 浏览器已打开 http://localhost:5173/
echo 两个服务在最小化窗口中运行, 本窗口可关闭.
echo 如需停止, 请双击 停止工具.bat
pause
