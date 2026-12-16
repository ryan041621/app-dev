from fastapi import APIRouter, HTTPException
from external_api import fetch_books, load_fallback_books
# 비동기 방식의 외부 엔드포인트(API)호출 
import httpx
from external_api import fetch_weather
from schemas import ExternalBook, WeatherResponse

router = APIRouter(tags=["외부 연동"] )

# 구글북스 호출 엔드포인트
# 리터럴 경로이므로 /books/{book_id}보다 먼저 선언한다
@router.get(
    "/books/external",
    summary="Google Books 도서 검색",
    response_model=list[ExternalBook],
    responses={
        502: {
            "description": "구글북스 오류 반환",
            "content": {
                "application/json": {
                    "examples": {
                        "upstream_error": {
                            "description": "구글북스 오류 반환",
                            "value": {"detail": "구글북스 오류 반환"},
                        },
                        "connection_error": {
                            "description": "구글북스 연결 실패",
                            "value": {"detail": "구글북스 연결 실패"},
                        },
                    },
                },
            },
        },
        504: {"description": "구글북스 응답 지연"},
    },
)
async def search_external_books(keyword: str, limit: int = 1, fallback: bool = False):
    """
    Google Books에서 도서를 검색합니다.

    - **keyword**: Google Books에 전달할 검색어
    - **limit**: Google Books에 요청할 최대 검색 결과 수
    - **fallback**: `True`이면 응답 지연 또는 요청 오류 시 대체 도서 목록을 반환합니다.

    `fallback`이 `False`이면 응답 시간 초과 시 HTTP 504, 오류 응답 또는 연결 실패 시 HTTP 502를 반환합니다.
    """
    try: 
        return await fetch_books(keyword, limit)
    except httpx.TimeoutException:
        if fallback:
            return load_fallback_books()
        raise HTTPException(status_code=504, detail='구글북스 응답 지연')
    except httpx.HTTPStatusError:
        if fallback:
            return load_fallback_books()
        raise HTTPException(status_code=502, detail='구글북스 오류 반환')
    except httpx.RequestError:
        if fallback:
            return load_fallback_books()
        raise HTTPException(status_code=502, detail='구글북스 연결 실패')
    

@router.get("/weather/raw", summary="날씨 조회 호출")
async def weather_raw(latitude:float=36.8, longitude:float=127.1):
    """
    외부 날씨 조회 함수를 호출합니다.

    명시적으로 발생시키는 HTTP 오류 상태 코드는 없습니다.
    """
    return await fetch_weather(latitude, longitude)    


# 온도 조회 엔드포인트 구현
# 온도정보 엔드포인트 정의
@router.get('/weather', summary="기온 조회", response_model=WeatherResponse )
async def weather(latitude:float=36.8, longitude:float=127.1):
    """
    위도와 경도를 외부 날씨 조회 함수에 전달하고 결과를 반환합니다.

    - **latitude**: 날씨 조회 함수에 전달할 위도
    - **longitude**: 날씨 조회 함수에 전달할 경도

    명시적으로 발생시키는 HTTP 오류 상태 코드는 없습니다.
    """
    
    return await fetch_weather(latitude, longitude)

