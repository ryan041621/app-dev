from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles
from routers import books, external, system

tags_metadata = [
    {"name": "도서", "description": "도서 등록, 조회, 검색"},
    {"name": "외부 연동", "description": "Google Books와 날씨 API 연동"},
    {"name": "시스템", "description": "서버 상태 확인"},
]

app = FastAPI(
    openapi_tags=tags_metadata,
    title="도서 관리 API",
    description="도서를 등록·조회하고 외부 검색으로 정보를 가져오는 API",
    version="1.0.0",
    contact={"name": "홍길동", "email": "hong@example.com"},
)

app.mount("/static", StaticFiles(directory="static"), name="static")

# 등록 순서 주의: /books/external 이 /books/{book_id} 보다 먼저 등록돼야 한다
app.include_router(system.router)
app.include_router(external.router)
app.include_router(books.router)
