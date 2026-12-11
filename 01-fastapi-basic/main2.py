
from fastapi import FastAPI, status, HTTPException
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, Field, field_validator


app = FastAPI()
app.mount("/static", StaticFiles(directory="static"), name="static")


# 도서 데이터
books = [
    {"id": 1, "title": "파이썬 입문", "author": "김철수", "year": 2021},
    {"id": 2, "title": "FastAPI 실전", "author": "이영희", "year": 2023},
    {"id": 3, "title": "파이썬 웹개발", "author": "김철수", "year": 2022},
    {"id": 4, "title": "데이터 분석 기초", "author": "박민수", "year": 2020},
    {"id": 5, "title": "FastAPI로 배우는 백엔드", "author": "이영희", "year": 2024},
]

# 리뷰 데이터
reviews = []


# 출판사 모델
class Publisher(BaseModel):
    name: str
    city: str = "서울"


# 도서 등록 모델
class BookCreate(BaseModel):
    title: str = Field(min_length=1, max_length=100)
    author: str = Field(min_length=1, max_length=50)
    year: int = Field(ge=1900, le=2100)
    tags: list[str] = Field(default_factory=list)
    publisher: Publisher | None = None

    @field_validator("title")
    @classmethod
    def strip_title(cls, v: str) -> str:
        v = v.strip()
        if not v:
            raise ValueError("제목은 공백일 수 없습니다")
        return v


# 도서 응답 모델
class BookResponse(BookCreate):
    id: int


# 리뷰 등록 모델
class ReviewCreate(BaseModel):
    book_id: int
    rating: int = Field(ge=1, le=5)
    comment: str = Field(min_length=1, max_length=200)


# 리뷰 응답 모델
class ReviewResponse(ReviewCreate):
    id: int


# 도서 등록
@app.post("/books", response_model=BookResponse,
          status_code=status.HTTP_201_CREATED)
def create_book(book: BookCreate):
    for b in books:
        if b["title"] == book.title:
            raise HTTPException(
                status_code=409,
                detail="이미 등록된 제목입니다"
            )

    new_id = max([b["id"] for b in books], default=0) + 1
    new_book = {"id": new_id, **book.model_dump()}
    books.append(new_book)
    return new_book


# 메인 페이지
@app.get("/")
def read_root():
    return {"message": "FastAPI 첫 서버"}


# 서버 상태 확인
@app.get("/health")
def health():
    return {"status": "ok"}


# API 정보
@app.get("/info")
def info():
    return {"name": "도서 관리 API", "version": "0.1.0"}


# 전체 도서 목록 조회 (리뷰 포함)
@app.get("/books")
def list_books():
    result = []

    for book in books:
        book_reviews = [
            r for r in reviews
            if r["book_id"] == book["id"]
        ]

        result.append({
            **book,
            "reviews": book_reviews
        })

    return result


# 도서 검색
@app.get("/books/search")
def search_books(keyword: str = ""):
    if not keyword:
        return books

    return [b for b in books if keyword in b["title"]]


# 도서 필터 및 정렬
@app.get("/books/filter")
def filter_books(author: str = "", sort: str = ""):
    result = books

    if author:
        result = [b for b in result if b["author"] == author]

    if sort == "year":
        result = sorted(result, key=lambda b: b["year"])

    return result


# 개별 도서 조회
@app.get("/books/{book_id}")
def read_book(book_id: int):
    for book in books:
        if book["id"] == book_id:
            return book

    raise HTTPException(
        status_code=404,
        detail="도서를 찾을 수 없습니다"
    )


# 리뷰 등록
@app.post("/reviews", response_model=ReviewResponse,
          status_code=status.HTTP_201_CREATED)
def create_review(review: ReviewCreate):

    # 도서 존재 여부 확인
    if not any(b["id"] == review.book_id for b in books):
        raise HTTPException(
            status_code=404,
            detail="도서를 찾을 수 없습니다"
        )

    # 리뷰 ID 생성
    new_id = len(reviews) + 1

    # 리뷰 데이터 생성
    new_review = {
        "id": new_id,
        **review.model_dump()
    }

    # 리뷰 저장
    reviews.append(new_review)

    return new_review


# 특정 도서의 리뷰 목록 조회
@app.get("/books/{book_id}/reviews",
         response_model=list[ReviewResponse])
def list_reviews(book_id: int):

    # 도서 존재 여부 확인
    if not any(b["id"] == book_id for b in books):
        raise HTTPException(
            status_code=404,
            detail="도서를 찾을 수 없습니다"
        )

    return [r for r in reviews if r["book_id"] == book_id]
