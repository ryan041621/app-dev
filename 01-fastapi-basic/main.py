# from fastapi import FastAPI, HTTPException
from fastapi import FastAPI
from fastapi import HTTPException
from fastapi.staticfiles import StaticFiles
from fastapi import status
from schemas import BookCreate, BookResponse, ReviewCreate, ReviewResponse, WeatherResponse
from external_api import fetch_books, fetch_weather
from schemas import BookCreate, BookResponse, ExternalBook, Publisher, WeatherResponse
from external_api import fetch_books, fetch_weather, load_fallback_books


# import os
# from dotenv import load_dotenv

# load_dotenv()

# GOOGLE_BOOKS_API_KEY = os.getenv("GOOGLE_BOOKS_API_KEY")

# if not GOOGLE_BOOKS_API_KEY:
#     print("경고: GOOGLE_BOOKS_API_KEY가 설정되지 않았습니다. .env 파일을 확인하세요.")

tags_metadata = [
    {"name": "도서", "description": "도서 등록, 조회, 검색"},
    {"name": "외부 연동", "description": "Google Books와 날씨 API 연동"},
    {"name": "시스템", "description": "서버 상태 확인"},
]


app = FastAPI(
    title="도서 관리 API",
    description="도서를 등록·조회하고 외부 검색으로 정보를 가져오는 API",
    version="1.0.0",
    contact={"name": "홍길동", "email": "hong@example.com"},
)

app.mount("/static", StaticFiles(directory="static"), name="static")

books = [
    {"id": 1, "title": "파이썬 입문", "author": "김철수", "year": 2021},
    {"id": 2, "title": "FastAPI 실전", "author": "이영희", "year": 2023},
    {"id": 3, "title": "파이썬 웹개발", "author": "김철수", "year": 2022},
    {"id": 4, "title": "데이터 분석 기초", "author": "박민수", "year": 2020},
    {"id": 5, "title": "FastAPI로 배우는 백엔드", "author": "이영희", "year": 2024},
]


@app.post(
    "/books",
    response_model=BookResponse,
    status_code=status.HTTP_201_CREATED,
    tags=["도서"],
    summary="도서 등록",
    response_description="등록된 도서 정보",
    responses={409: {"description": "기존에 등록된 도서입니다."}},
)
def create_book(book: BookCreate):
    """
    새 도서를 등록합니다.

    - **book**: 등록할 도서 정보입니다.
        - **title**: 도서 제목입니다(1~100자).
        - **year**: 출판 연도입니다(1900~2100년).
        - **author**: 저자 이름입니다(1~50자).
        - **tags**: 도서 태그 목록입니다. 기본값은 빈 목록입니다.
        - **publisher**: 선택 입력하는 출판사 정보입니다.
            - **name**: 출판사 이름입니다.
            - **city**: 출판사 소재 도시입니다. 기본값은 서울입니다.

    같은 제목의 도서가 이미 있으면 409를 반환합니다.
    """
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

@app.get("/", tags=["시스템"], summary="서버 안내 메시지 조회")
def read_root():
    """
    서버 안내 메시지를 반환합니다.

    별도로 지정한 오류 상태 코드는 없습니다.
    """
    return {"message": "FastAPI 첫 서버"}

@app.get("/health", tags=["시스템"], summary="서버 상태 확인")
def health():
    """
    서버 상태를 `ok`로 반환합니다.

    별도로 지정한 오류 상태 코드는 없습니다.
    """
    # print('hello')
    return {"status":"ok"}

@app.get("/info", tags=["시스템"], summary="API 정보 조회")
def info():
    """
    API 이름과 버전을 반환합니다.

    별도로 지정한 오류 상태 코드는 없습니다.
    """
    return {"name": "도서 관리 API", "version": "0.1.0"}

@app.get("/books", tags=["도서"], summary="도서 목록 조회")
def list_books():
    """
    등록된 도서 전체를 반환합니다.

    별도로 지정한 오류 상태 코드는 없습니다.
    """
    return books

#쿼리파라미터 (검색용)
@app.get("/books/search", tags=["도서"], summary="도서 제목 검색")
def search_books(keyword: str=""):
    """
    제목에 검색어가 포함된 도서를 반환합니다.

    - **keyword**: 제목에서 찾을 검색어입니다. 생략하거나 비워 두면 전체 도서를 반환합니다.

    별도로 지정한 오류 상태 코드는 없습니다.
    """
    if not keyword:
        return books
    return [b for b in books if keyword in b['title']]

@app.get("/books/filter", tags=["도서"], summary="도서 저자별 조회 및 정렬")
def filter_books(author: str="", sort: str=""):
    """
    저자와 정렬 조건에 따라 도서 목록을 반환합니다.

    - **author**: 저자 이름이 이 값과 일치하는 도서만 조회합니다. 비워 두면 모든 저자를 포함합니다.
    - **sort**: `year`를 지정하면 출판 연도 오름차순으로 정렬합니다.

    별도로 지정한 오류 상태 코드는 없습니다.
    """
    result = books
    if author:
        result = [ b for b in result if b['author'] == author] #리스트컴프리헨션
    if sort == "year":
        result = sorted(result, key=lambda b : b['year'])
    return result

# google books 호출 엔드포인트
# 리터럴 경로이므로 /books/{book_id}보다 먼저 선언한다
@app.get(
    "/books/external",
    response_model=list[ExternalBook],
    tags=["외부 연동"],
    summary="Google Books 도서 검색",
    responses={
        504: {"description": "외부 API 응답이 지연됩니다"},
        502: {
            "description": "외부 API가 오류를 반환했습니다\n\n외부 API에 연결할 수 없습니다"
        },
    },
)
async def search_external_books(keyword: str, limit: int = 5, fallback: bool = False):
    """
    Google Books에서 도서를 검색합니다.

    - **keyword**: Google Books에 전달할 검색어입니다.
    - **limit**: 요청할 최대 검색 결과 수입니다. 기본값은 5입니다.
    - **fallback**: `True`이면 시간 초과, HTTP 오류 또는 요청 오류 시 샘플 도서 목록을 반환합니다. 기본값은 `False`입니다.

    `fallback`이 `False`이면 시간 초과 시 504를, HTTP 오류나 그 밖의 요청 오류 시 502를 반환합니다.
    """
    try:
        return await fetch_books(keyword, limit)
    except httpx.TimeoutException:
        if fallback:
            return load_fallback_books()
        raise HTTPException(status_code=504, detail="외부 API 응답이 지연됩니다")
    except httpx.HTTPStatusError:
        if fallback:
            return load_fallback_books()
        raise HTTPException(status_code=502, detail="외부 API가 오류를 반환했습니다")
    except httpx.RequestError:
        if fallback:
            return load_fallback_books()
        raise HTTPException(status_code=502, detail="외부 API에 연결할 수 없습니다")

#경로파라미터
@app.get(
    "/books/{book_id}",
    tags=["도서"],
    summary="도서 단건 조회",
    responses={404: {"description": "도서를 찾을 수 없습니다"}},
)
# @app.get("/books/book_id")
def read_book(book_id: int):
    """
    ID에 해당하는 도서 한 권을 반환합니다.

    - **book_id**: 조회할 도서의 ID입니다.

    해당 ID의 도서가 없으면 404를 반환합니다.
    """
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
    tags=["도서"],
    summary="도서 리뷰 등록",
    responses={404: {"description": "도서를 찾을 수 없습니다"}},
)
async def create_review(review: ReviewCreate):
    """
    도서에 리뷰를 등록합니다.

    - **review**: 등록할 리뷰 정보입니다.
        - **book_id**: 리뷰를 등록할 도서의 ID입니다.
        - **rating**: 도서 평점입니다(1~5점).
        - **comment**: 리뷰 내용입니다(1~200자).

    해당 ID의 도서가 없으면 404를 반환합니다.
    """
    read_book(review.book_id)

    new_review = ReviewResponse(id=len(reviews) + 1, **review.model_dump())
    reviews.append(new_review)
    return new_review


@app.get(
    "/books/{book_id}/reviews",
    response_model=list[ReviewResponse],
    tags=["도서"],
    summary="도서별 리뷰 목록 조회",
    responses={404: {"description": "도서를 찾을 수 없습니다"}},
)
def list_book_reviews(book_id: int):
    """
    지정한 도서에 등록된 리뷰 목록을 반환합니다.

    - **book_id**: 리뷰를 조회할 도서의 ID입니다.

    해당 ID의 도서가 없으면 404를 반환합니다.
    """
    read_book(book_id)
    return [review for review in reviews if review.book_id == book_id]


# # 비동기 실험
# import asyncio
# import time


# # 정상적인 비동기 처리
# @app.get("/slow-async", tags=["학습용"], summary="비동기 대기 실습")
# async def slow_async():
#     """
#     asyncio.sleep으로 3초간 비동기 대기합니다.
#
#     별도로 지정한 오류 상태 코드는 없습니다.
#     """
#     await asyncio.sleep(3)
#     return {"type": "async", "message": "3초 대기 완료"}

# # 비동기 대상 지정을 하지 않은 코드
# @app.get("/slow-block", tags=["학습용"], summary="블로킹 대기 실습")
# async def slow_block():
#     """
#     time.sleep으로 현재 스레드를 3초간 멈춥니다.
#
#     별도로 지정한 오류 상태 코드는 없습니다.
#     """
#     time.sleep(3)
#     return {"type": "block", "message": "3초 대기 완료"}


# 비동기 방식의 외부 엔드포인트(API)호출 
import httpx
from external_api import fetch_weather

@app.get("/weather/raw", tags=["외부 연동"], summary="날씨 조회 함수 호출")
async def weather_raw():
    """
    좌표 인자 없이 `fetch_weather()`를 호출합니다.

    별도로 지정한 오류 상태 코드는 없습니다.
    """
    return await fetch_weather()

# 온도 조회 엔드포인트 구현
# 온도정보 엔드포인트 정의
@app.get('/weather', response_model=WeatherResponse, tags=["외부 연동"], summary="현재 기온 조회")
async def weather(latitude:float=36.8, longitude:float=127.1):
    """
    `fetch_weather`가 반환한 현재 기온 정보를 전달합니다.

    - **latitude**: `fetch_weather`에 전달할 위도입니다. 기본값은 36.8입니다.
    - **longitude**: `fetch_weather`에 전달할 경도입니다. 기본값은 127.1입니다.

    별도로 지정한 오류 상태 코드는 없습니다.
    """
    return await fetch_weather(latitude, longitude)

