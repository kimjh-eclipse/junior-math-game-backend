@echo off
echo ===== 어린이 수학 게임 백엔드 서버 실행 =====
echo.

echo 가상환경 활성화...
call venv\Scripts\activate.bat

echo 개발 서버 시작...
echo 서버가 실행되면 http://localhost:8000 에서 접속 가능합니다.
echo 종료하려면 Ctrl+C를 누르세요.
echo.

python manage.py runserver