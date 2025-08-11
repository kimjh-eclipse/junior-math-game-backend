# Python 설치 및 환경 설정 가이드

## 1. Python 3.11 설치

### 방법 1: Python.org에서 직접 다운로드 (권장)
1. https://www.python.org/downloads/ 접속
2. "Download Python 3.11.x" 클릭하여 다운로드
3. 설치 시 **"Add Python to PATH"** 체크박스 반드시 선택
4. "Install Now" 클릭

### 방법 2: Chocolatey 사용 (관리자 권한 필요)
```powershell
# PowerShell을 관리자 권한으로 실행
choco install python --version=3.11.9
```

### 방법 3: Scoop 사용
```powershell
# PowerShell에서 실행
scoop install python
```

## 2. 설치 확인

설치 후 새 터미널을 열고 다음 명령어로 확인:

```bash
python --version
# 또는
python3 --version

pip --version
```

## 3. 가상환경 생성 및 활성화

```bash
# 프로젝트 디렉토리로 이동
cd C:\Users\OXP2\Documents\GitHub\junior-math-game-backend

# 가상환경 생성
python -m venv venv

# 가상환경 활성화 (Windows)
venv\Scripts\activate

# 가상환경 활성화 확인 (프롬프트 앞에 (venv) 표시됨)
```

## 4. 의존성 패키지 설치

```bash
# 가상환경이 활성화된 상태에서
pip install --upgrade pip
pip install -r requirements.txt
```

## 5. Django 프로젝트 초기 설정

```bash
# 데이터베이스 마이그레이션
python manage.py makemigrations
python manage.py migrate

# 슈퍼유저 생성
python manage.py createsuperuser

# 개발 서버 실행
python manage.py runserver
```

## 6. 환경변수 설정

`.env` 파일을 생성하고 다음 내용을 추가:

```env
SECRET_KEY=june-secret-key-for-ys
DEBUG=True
DATABASE_ENGINE=django.db.backends.sqlite3
DATABASE_NAME=db.sqlite3
GOOGLE_CLIENT_ID=your-google-client-id-here
GOOGLE_CLIENT_SECRET=your-google-client-secret-here
```

## 7. 테스트 실행

```bash
# 모든 테스트 실행
python manage.py test

# 또는 pytest 사용
python -m pytest

# 테스트 실행 스크립트 사용
python test_runner.py
```

## 8. 문제 해결

### Python 명령어를 찾을 수 없는 경우
1. Windows 키 + R → `sysdm.cpl` 실행
2. "고급" 탭 → "환경 변수" 클릭
3. 시스템 변수의 "Path"에 다음 경로 추가:
   - `C:\Users\OXP2\AppData\Local\Programs\Python\Python311\`
   - `C:\Users\OXP2\AppData\Local\Programs\Python\Python311\Scripts\`

### 가상환경 활성화 오류
PowerShell 실행 정책 문제인 경우:
```powershell
Set-ExecutionPolicy -ExecutionPolicy RemoteSigned -Scope CurrentUser
```

## 9. IDE 설정

### VS Code 설정
1. Python 확장 설치
2. Ctrl+Shift+P → "Python: Select Interpreter"
3. `venv\Scripts\python.exe` 선택

### PyCharm 설정
1. File → Settings → Project → Python Interpreter
2. "Add Interpreter" → "Existing environment"
3. `venv\Scripts\python.exe` 선택