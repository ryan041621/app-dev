# 📚 FastAPI 도서 관리 API 실습

FastAPI로 도서 관리 REST API를 만들고, HTTPX로 외부 API를 호출하는 실습 프로젝트입니다.

## ✨ 주요 기능

- 📚 도서 등록·조회·수정·삭제, 제목 검색, 필터링 및 정렬
- ⭐ 도서 리뷰 등록 및 조회
- 🔎 Google Books 도서 검색 및 요청 실패 시 샘플 데이터 반환 옵션
- 🌡️ Open-Meteo 연동을 통한 기온 조회 (현재 위도 `36.8`, 경도 `127.1` 고정)
- 🔄 HTTPX 동기·비동기 요청 예제와 실행 시간 비교

## 🛠 설치 방법

Python 3.10 이상과 Git이 필요합니다. 명령은 Windows PowerShell 기준입니다.

1. 📥 저장소를 클론하고 실습 폴더로 이동합니다.

   ```powershell
   git clone https://github.com/yleessam/2026_aio5.git
   cd 2026_aio5/app-dev
   ```

2. ⚙️ 가상 환경을 만들고 의존성을 설치합니다.

   ```powershell
   python -m venv .venv
   .\.venv\Scripts\python.exe -m pip install fastapi uvicorn httpx python-dotenv
   ```

3. 🚀 FastAPI 서버를 실행합니다.

   ```powershell
   cd 01-fastapi-basic
   ..\.venv\Scripts\python.exe -m uvicorn main:app --reload
   ```

   [서버 상태 확인](http://127.0.0.1:8000/health)에서 실행 여부를 확인할 수 있습니다.

Google Books 검색을 사용하려면 `01-fastapi-basic/.env`에 아래 값을 설정합니다. 외부 도서 검색 요청에서 `fallback=true`를 사용하면 외부 요청 오류나 시간 초과 시 샘플 도서가 반환됩니다.

```dotenv
GOOGLE_BOOKS_API_KEY=발급받은_API_키
EXTERNAL_TIMEOUT=5.0
```

## 📝 문서

- [FastAPI 실습 가이드](../guide/FastAPI.md)에서 학습 자료를 확인할 수 있습니다.
- [Swagger UI](http://127.0.0.1:8000/docs)에서 요청 형식을 확인하고 API를 호출할 수 있습니다.
- [ReDoc](http://127.0.0.1:8000/redoc)에서 엔드포인트와 데이터 모델을 읽을 수 있습니다.
- [정적 실습 페이지](http://127.0.0.1:8000/static/01-status.html)에서 서버 상태 조회 예제를 실행할 수 있습니다.
- [HTTPX 실습 코드](./02-httpx-basic/)에서 동기·비동기 요청 예제를 확인할 수 있습니다.
