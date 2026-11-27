@echo off
cd /d C:\Users\swayam\Desktop\swayam\project1\backend
uvicorn app.main:app --host 0.0.0.0 --port 8001
pause
