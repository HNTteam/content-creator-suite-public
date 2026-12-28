@echo off
rem Cap nhat bo Content (va bo Edit neu co) tu GitHub. Nhap dup chuot.
node "%~dp0scripts\update.mjs" %* & pause & exit /b
