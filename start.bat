@echo off
cd /d "c:\Users\gokul\Documents\dev\test ai"
start "FastAPI Server" cmd /k "C:/Python313/python.exe -m uvicorn src.main:app --host 127.0.0.1 --port 8001"
cd /d "c:\Users\gokul\Documents\dev\test ai\my-react-app"
start "React App" cmd /k "npm start"
