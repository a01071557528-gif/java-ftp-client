@echo off
cd /d "%~dp0"
javac -encoding UTF-8 -d out src\*.java
if errorlevel 1 (echo [!] compile failed & pause & exit /b)
java -cp out Main
pause
