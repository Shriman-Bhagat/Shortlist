@echo off
cd /d "%~dp0"
where tailscale >nul 2>nul
if errorlevel 1 (
 echo Install Tailscale on both devices from https://tailscale.com/download and sign in.
 pause
 exit /b 1
)
echo Use only on your own private Tailscale network.
echo Check whether port 443 is already used by another Tailscale Serve app.
tailscale serve status
choice /M "Serve Shortlist on this laptop's private Tailscale HTTPS address"
if errorlevel 2 exit /b 0
tailscale serve --bg http://127.0.0.1:8787
tailscale serve status
pause
