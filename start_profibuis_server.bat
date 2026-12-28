@echo off
cd /d "C:\Users\cbabu\.gemini\antigravity\scratch\Profibuis\Profibuis"
start "" /B "C:\Users\cbabu\.gemini\antigravity\scratch\ValueOS\.venv\Scripts\python.exe" -m uvicorn backend.app.main:app --host 127.0.0.1 --port 8000
echo Profibuis server started at http://127.0.0.1:8000
