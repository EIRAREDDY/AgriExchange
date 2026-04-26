@echo off
REM Quick deployment setup script for AgriExchange

echo ===================================
echo AgriExchange Quick Deploy
echo ===================================
echo.

REM Check if ngrok is installed
where ngrok >nul 2>nul
if %ExitCode% neq 0 (
    echo ngrok is not installed. Installing...
    echo.
    echo 1. Download from: https://ngrok.com/download
    echo 2. Extract and add to your PATH
    echo 3. Run: ngrok config add-authtoken YOUR_AUTHTOKEN
    echo.
    pause
    exit /b 1
)

echo Starting servers with ngrok tunneling...
echo.

REM Start Django backend in background
echo Starting Django backend on port 8000...
start cmd /k "cd backend && python manage.py runserver 8000"

REM Start frontend in background
echo Starting frontend on port 5500...
start cmd /k "cd frontend && python -m http.server 5500"

echo Waiting for servers to start (5 seconds)...
timeout /t 5 /nobreak

REM Create ngrok tunnels
echo.
echo Creating ngrok tunnels...
echo.

echo Backend API tunnel (port 8000):
ngrok http 8000 --region us --log=stdout > backend_tunnel.log &

timeout /t 3 /nobreak

echo Frontend tunnel (port 5500):
ngrok http 5500 --region us --log=stdout > frontend_tunnel.log &

echo.
echo ===================================
echo Your deployment URLs:
echo ===================================
echo.
echo Check the terminal windows for ngrok URLs:
echo Frontend: http://...ngrok.io (check frontend_tunnel.log)
echo Backend: http://...ngrok.io (check backend_tunnel.log)
echo.
echo Update frontend/js/api.js with the backend URL
echo.
pause