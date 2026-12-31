@echo off
title GRE-Vocab-Shorts Artifact Watcher
cd /d "%~dp0"
echo Starting GitHub Actions artifact watcher...
echo Output folder: D:\Vocab Word Md file\A\
echo Press Ctrl+C to stop cleanly.
echo.
python scripts\watch_and_download.py --interval 30
echo.
pause
