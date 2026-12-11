# from fastapi import FastAPI, HTTPException
from fastapi import FastAPI
from fastapi import HTTPException
from fastapi.staticfiles import StaticFiles
from fastapi import status
from schemas import BookCreate, BookResponse, ReviewCreate, ReviewResponse, WeatherResponse

app = FastAPI()
app.mount("/static", StaticFiles(directory="static"), name="static")

books = [
    {"id": 1, "title": "파이썬 입문", "author": "김철수", "year": 2021},
    {"id": 2, "title": "FastAPI 실전", "author": "이영희", "year": 2023},
    {"id": 3, "title": "파이썬 웹개발", "author": "김철수", "year": 2022},
    {"id": 4, "title": "데이터 분석 기초", "author": "박민수", "year": 2020},
    {"id": 5, "title": "FastAPI로 배우는 백엔드", "author": "이영희", "year": 2024},
]


@app.post("/books", response_model=BookResponse, status_code=status.HTTP_201_CREATED)
def create_book(book: BookCreate):
    #등록된 도서인지 검증
    for b in books:
        if b['title'] == book.title:
            raise HTTPException(status_code=409, detail="기존에 등록된 도서입니다.")
    #등록처리
    new_id = max([b['id'] for b in books]) + 1
    # new_book = { "id":new_id, "title":book.title, "author":book.author, "year":book.year }
    new_book = {"id": new_id, **book.model_dump()}
    books.append(new_book)
    return new_book

@app.get("/")
def read_root():
    return {"message": "FastAPI 첫 서버"}

@app.get("/health")
def health():
    # print('hello')
    return {"status":"ok"}

@app.get("/info")
def info():
    return {"name": "도서 관리 API", "version": "0.1.0"}

@app.get("/books")
def list_books():
    return books

#쿼리파라미터 (검색용)
@app.get("/books/search")
def search_books(keyword: str=""):
    if not keyword:
        return books
    return [b for b in books if keyword in b['title']]

@app.get("/books/filter")
def filter_books(author: str="", sort: str=""):
    result = books
    if author:
        result = [ b for b in result if b['author'] == author] #리스트컴프리헨션
    if sort == "year":
        result = sorted(result, key=lambda b : b['year'])
    return result

#경로파라미터
@app.get("/books/{book_id}")
# @app.get("/books/book_id")
def read_book(book_id: int):
    for book in books:
        if book['id'] == book_id:
            return book
    # return {"error": "not found"}
    raise HTTPException(status_code=404, detail="도서를 찾을 수 없습니다")



# 바이브코딩으로 추가한 리뷰 엔드포인트



reviews: list[ReviewResponse] = []


@app.post(
    "/reviews",
    response_model=ReviewResponse,
    status_code=status.HTTP_201_CREATED,
)
async def create_review(review: ReviewCreate):
    read_book(review.book_id)

    new_review = ReviewResponse(id=len(reviews) + 1, **review.model_dump())
    reviews.append(new_review)
    return new_review


@app.get("/books/{book_id}/reviews", response_model=list[ReviewResponse])
def list_book_reviews(book_id: int):
    read_book(book_id)
    return [review for review in reviews if review.book_id == book_id]


# 비동기 실험
import asyncio
import time


# 정상적인 비동기 처리
@app.get("/slow-async")
async def slow_async():
    await asyncio.sleep(3)
    return {"type": "async", "message": "3초 대기 완료"}

# 비동기 대상 지정을 하지 않은 코드
@app.get("/slow-block")
async def slow_block():
    time.sleep(3)
    return {"type": "block", "message": "3초 대기 완료"}


# 비동기 방식의 외부 엔드포인트(API)호출 
import httpx

@app.get("/weather/raw")
async def weather_raw():
    async with httpx.AsyncClient(timeout=5.0) as client:
        response = await client.get(
            "https://api.open-meteo.com/v1/forecast",
            params={
                "latitude": 36.8,
                "longitude": 127.1,
                "current": "temperature_2m",
            },
        )
        return response.json()

# 온도 조회 엔드포인트 구현

# 온도정보 엔드포인트 정의
@app.get('/weather', response_model=WeatherResponse )
async def weather(latitude:float=36.8, longitude:float=127.1):
    async with httpx.AsyncClient(timeout=5.0) as client:
        response = await client.get(
            "https://api.open-meteo.com/v1/forecast",
            params={
                "latitude": 36.8,
                "longitude": 127.1,
                "current": "temperature_2m",
            },
        )
        data = response.json()
        res = WeatherResponse(latitude=data['latitude'],
                              logintude=data['longitude'],
                              temperature=data['current']['temperature_2m'],
                              time=data['current']['time'])
        return res
