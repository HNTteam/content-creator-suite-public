@echo off
rem Bo cai 1 lenh cho Content Creator (Windows). Nhap dup chuot, dat thu muc o dau cung duoc.
rem   install.cmd [--offline] [--video-suite "D:\path\video-skills-suite"] [--workspace "D:\Du-an"] [--skip-system]
setlocal
powershell -NoProfile -ExecutionPolicy Bypass -File "%~dp0install.ps1" %*
set ERR=%ERRORLEVEL%
if "%~1"=="" pause
exit /b %ERR%
