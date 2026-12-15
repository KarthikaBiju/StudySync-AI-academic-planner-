@echo off
title Push StudySync AI to GitHub
cd /d "%~dp0"
echo ===================================================================
echo           Pushing StudySync AI to GitHub Repository
echo ===================================================================
echo Target: https://github.com/KarthikaBiju/StudySync-AI-academic-planner-
echo.
tools\git\cmd\git.exe remote remove origin 2>nul
tools\git\cmd\git.exe remote add origin https://github.com/KarthikaBiju/StudySync-AI-academic-planner-.git
tools\git\cmd\git.exe branch -M main
tools\git\cmd\git.exe push -f -u origin main
echo.
echo ===================================================================
echo If prompted above, enter your GitHub Username and Token.
echo ===================================================================
pause
