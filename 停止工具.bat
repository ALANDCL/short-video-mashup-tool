@echo off
title Stop Mashup Tool

echo 正在停止后端 18000 与前端 5173 ...

for /f "tokens=5" %%a in ('netstat -ano ^| findstr ":18000" ^| findstr LISTENING') do taskkill /PID %%a /F >nul 2>&1 && echo [已停止] 后端 PID=%%a

for /f "tokens=5" %%a in ('netstat -ano ^| findstr ":5173" ^| findstr LISTENING') do taskkill /PID %%a /F >nul 2>&1 && echo [已停止] 前端 PID=%%a

echo.
echo 完成. 没有输出"已停止"说明服务本来就没在运行.
pause
