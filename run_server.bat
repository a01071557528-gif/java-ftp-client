@echo off
cd /d "%~dp0"
where py >nul 2>nul && (py ftp_test_server.py & pause & exit /b)
if exist "%USERPROFILE%\anaconda3\python.exe" ("%USERPROFILE%\anaconda3\python.exe" ftp_test_server.py & pause & exit /b)
if exist "%USERPROFILE%\Anaconda3\python.exe" ("%USERPROFILE%\Anaconda3\python.exe" ftp_test_server.py & pause & exit /b)
python ftp_test_server.py
echo.
echo [!] Python was not found or the server stopped.
pause
