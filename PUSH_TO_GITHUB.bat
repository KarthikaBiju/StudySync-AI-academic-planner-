@echo off
title Push StudySync AI to GitHub
cd /d "%~dp0"
echo ===================================================================
echo           Pushing StudySync AI to GitHub Repository
echo ===================================================================
echo Target: https://github.com/KarthikaBiju/StudySync-AI-academic-planner-
echo.
set "GIT_EXE=%LOCALAPPDATA%\GitHubDesktop\app-3.7.1\resources\app\git\cmd\git.exe"
if not exist "%GIT_EXE%" set "GIT_EXE=tools\git\cmd\git.exe"

"%GIT_EXE%" remote remove origin 2>nul
"%GIT_EXE%" remote add origin https://github.com/KarthikaBiju/StudySync-AI-academic-planner-.git
"%GIT_EXE%" branch -M main
"%GIT_EXE%" push -f -u origin main
echo.
echo ===================================================================
echo Done! If a browser window popped up, sign in and click Authorize.
echo ===================================================================
pause
