@echo off
rem Photo tagger: opens in your browser. Close this window (or press Ctrl+C) to stop it.
cd /d "%~dp0..\.."
py -3 tools\photo-tagger\app.py
if errorlevel 1 pause
