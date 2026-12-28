@echo off
rem Cai moi hoac cap nhat bo Content (Windows): setup.cmd [--with-edit] [--offline]
setlocal
set SUITE_ENTRY=setup
powershell -NoProfile -ExecutionPolicy Bypass -File "%~dp0install.ps1" %* & exit /b
