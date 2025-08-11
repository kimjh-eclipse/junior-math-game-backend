@echo off
echo ===== 어린이 수학 게임 백엔드 환경 설정 =====
echo.

echo 1. Python 버전 확인...
python --version
if %errorlevel% neq 0 (
    echo Python이 설치되지 않았거나 PATH에 등록되지 않았습니다.
    echo setup_python.md 파일을 참조하여 Python을 먼저 설치해주세요.
    pause
    exit /b 1
)
echo.

echo 2. 가상환경 생성...
if not exist "venv" (
    python -m venv venv
    echo 가상환경이 생성되었습니다.
) else (
    echo 가상환경이 이미 존재합니다.
)
echo.

echo 3. 가상환경 활성화...
call venv\Scripts\activate.bat
echo.

echo 4. pip 업그레이드...
python -m pip install --upgrade pip
echo.

echo 5. 의존성 패키지 설치...
pip install -r requirements.txt
echo.

echo 6. 데이터베이스 마이그레이션...
python manage.py makemigrations
python manage.py migrate
echo.

echo ===== 환경 설정 완료 =====
echo.
echo 다음 명령어로 개발 서버를 실행할 수 있습니다:
echo   venv\Scripts\activate
echo   python manage.py runserver
echo.
echo 슈퍼유저 생성:
echo   python manage.py createsuperuser
echo.
echo 테스트 실행:
echo   python manage.py test
echo   또는
echo   python test_runner.py
echo.
pause