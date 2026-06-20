@echo off
title CallCentre Pro Server
cd /d "D:\Call 2"
echo Starting Call Center Website...
echo.
echo Local access: http://localhost:5000
echo.
echo Starting Flask app...
start /B .venv\Scripts\python app.py
timeout /t 4 /nobreak
echo.
echo -------------------------------------------------------------
echo Creating Online Link via Ngrok...
echo -------------------------------------------------------------
echo.
echo Please copy the Forwarding URL that appears below!
echo.
ngrok http 5000 --log=stdout
pause
