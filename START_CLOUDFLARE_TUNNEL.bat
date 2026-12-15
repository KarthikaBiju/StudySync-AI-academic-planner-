@echo off
title StudySync AI - Cloudflare Public Tunnel
echo ===================================================================
echo           StudySync AI - Live Cloudflare Public Deployment
echo ===================================================================
echo Connecting http://127.0.0.1:5000 to Cloudflare's Global Network...
echo.
"%~dp0tools\cloudflared.exe" tunnel --protocol http2 --url http://127.0.0.1:5000
pause
