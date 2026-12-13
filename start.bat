@echo off
chcp 65001 > nul
cd /d "%~dp0"

echo ==========================================
echo   PrivacyGuard 실행
echo ==========================================

if not exist ".venv\Scripts\python.exe" (
    echo [1/2] 가상환경을 만드는 중입니다...
    py -3.11 -m venv .venv 2>nul || python -m venv .venv
    if errorlevel 1 (
        echo Python 을 찾을 수 없습니다. Python 3.11 을 설치한 뒤 다시 실행하세요.
        pause
        exit /b 1
    )
    echo [2/2] 필요한 패키지를 설치하는 중입니다. 처음 한 번만 몇 분 걸립니다...
    ".venv\Scripts\python.exe" -m pip install --upgrade pip
    ".venv\Scripts\python.exe" -m pip install -r requirements.txt
    if errorlevel 1 (
        echo 패키지 설치에 실패했습니다. 인터넷 연결을 확인하세요.
        pause
        exit /b 1
    )
)

echo 브라우저에서 http://localhost:8501 이 열립니다. 종료하려면 이 창에서 Ctrl+C 를 누르세요.
".venv\Scripts\python.exe" -m streamlit run app.py
pause
