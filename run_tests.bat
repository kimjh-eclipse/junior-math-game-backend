@echo off
echo ===== 어린이 수학 게임 백엔드 테스트 실행 =====
echo.

echo 가상환경 활성화...
call venv\Scripts\activate.bat

echo.
echo 선택하세요:
echo 1. 모든 테스트 실행
echo 2. accounts 앱 테스트만 실행
echo 3. games 앱 테스트만 실행
echo 4. 통합 테스트만 실행
echo 5. 커버리지와 함께 테스트 실행
echo.
set /p choice=선택 (1-5): 

if "%choice%"=="1" (
    echo 모든 테스트 실행 중...
    python manage.py test
) else if "%choice%"=="2" (
    echo accounts 앱 테스트 실행 중...
    python manage.py test accounts
) else if "%choice%"=="3" (
    echo games 앱 테스트 실행 중...
    python manage.py test games
) else if "%choice%"=="4" (
    echo 통합 테스트 실행 중...
    python -m pytest tests/test_integration.py -v
) else if "%choice%"=="5" (
    echo 커버리지 테스트 실행 중...
    python test_runner.py --coverage
) else (
    echo 잘못된 선택입니다.
    pause
    exit /b 1
)

echo.
echo 테스트 완료!
pause