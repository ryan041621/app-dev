from fastapi import APIRouter

router = APIRouter(tags=['시스템'])

@router.get("/", summary="서버 기본 메시지 조회")
def read_root():
    """
    서버의 기본 메시지를 반환합니다.

    명시적으로 발생시키는 HTTP 오류 상태 코드는 없습니다.
    """
    return {"message": "FastAPI 첫 서버"}

@router.get("/health", summary="서버 상태 확인")
def health():
    """
    서버 상태 값으로 `ok`를 반환합니다.

    명시적으로 발생시키는 HTTP 오류 상태 코드는 없습니다.
    """
    # print('hello')
    return {"status":"ok"}

@router.get("/info", summary="API 정보 조회")
def info():
    """
    도서 관리 API의 이름과 버전을 반환합니다.

    명시적으로 발생시키는 HTTP 오류 상태 코드는 없습니다.
    """
    return {"name": "도서 관리 API", "version": "0.1.0"}
