@echo off
chcp 65001 >nul
echo 고급 윈도우 프로세스 관리자를 시작합니다...
echo.

REM Python이 설치되어 있는지 확인
python --version >nul 2>&1
if errorlevel 1 (
    echo 오류: Python이 설치되어 있지 않습니다.
    echo Python을 설치한 후 다시 시도해주세요.
    pause
    exit /b 1
)

REM 필요한 패키지 설치
echo 필요한 패키지를 설치합니다...
pip install -r requirements.txt

REM 고급 프로그램 실행
echo.
echo 고급 프로그램을 실행합니다...
python advanced_process_finder.py

pause
