# 어린이 수학 게임 백엔드

Django를 기반으로 한 어린이 수학 게임 백엔드 API입니다. Google OAuth 인증을 지원합니다.

## 주요 기능

- 🔐 Google OAuth 소셜 로그인
- 👤 사용자 프로필 관리 (나이, 학년 등)
- 🎯 수학 게임 결과 저장 및 관리
- 📊 게임 결과 및 통계 추적
- 🏆 개인 점수 및 성취도 관리

## 설치 및 실행

### 1. 의존성 설치

```bash
pip install -r requirements.txt
```

### 2. 환경변수 설정

`.env.example` 파일을 `.env`로 복사하고 필요한 값들을 설정하세요:

```bash
cp .env.example .env
```

### 3. Google OAuth 설정

1. [Google Cloud Console](https://console.cloud.google.com/)에서 새 프로젝트 생성
2. Google+ API 활성화
3. OAuth 2.0 클라이언트 ID 생성:
   - 애플리케이션 유형: 웹 애플리케이션
   - 승인된 자바스크립트 원본: `http://localhost:8000`
   - 승인된 리디렉션 URI: `http://localhost:8000/accounts/google/login/callback/`
4. `.env` 파일에 `GOOGLE_CLIENT_ID`와 `GOOGLE_CLIENT_SECRET` 설정

### 4. 데이터베이스 마이그레이션

```bash
python manage.py makemigrations
python manage.py migrate
```

### 5. 슈퍼유저 생성

```bash
python manage.py createsuperuser
```

### 6. 개발 서버 실행

```bash
python manage.py runserver
```

서버가 실행되면 `http://localhost:8000`에서 애플리케이션에 접속할 수 있습니다.

## API 엔드포인트

### 인증 관련
- `GET /` - 홈페이지
- `GET /dashboard/` - 사용자 대시보드
- `POST /accounts/google/login/` - Google 로그인

### 사용자 관련
- `GET /api/accounts/profile/` - 사용자 프로필 조회
- `PUT /api/accounts/profile/` - 사용자 프로필 수정
- `GET /api/accounts/stats/` - 사용자 게임 통계

### 게임 관련
- `POST /api/games/submit/` - 답안 제출 및 결과 저장
- `GET /api/games/results/` - 게임 결과 목록
- `GET /api/games/stats/` - 게임 통계

## 프로젝트 구조

```
junior-math-game-backend/
├── junior_math_backend/     # Django 설정
├── accounts/               # 사용자 관리 앱
├── games/                 # 게임 로직 앱
├── templates/            # HTML 템플릿
├── requirements.txt      # 의존성 목록
└── .env.example         # 환경변수 예시
```

## 개발 가이드

### 데이터베이스 스키마 변경

```bash
python manage.py makemigrations
python manage.py migrate
```

## 배포

### 환경변수 설정
- `DEBUG=False`
- `SECRET_KEY`: 강력한 비밀키 생성
- 데이터베이스 설정 (PostgreSQL 권장)
- `ALLOWED_HOSTS` 설정

### 정적 파일 수집
```bash
python manage.py collectstatic
```