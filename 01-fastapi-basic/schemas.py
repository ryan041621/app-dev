from pydantic import BaseModel, Field, field_validator

class Publisher(BaseModel):
    name: str = Field(description="출판사 이름", examples=["한빛미디어"])
    city: str = Field(default="서울", description="출판사 소재 도시", examples=["서울"])

class BookCreate(BaseModel):
    title: str = Field(min_length=1, max_length=100,
                        description="도서 제목",
                        examples=["처음 시작하는 FastAPI"],)
    author: str = Field(min_length=1, max_length=50,
                        description="저자 이름", examples=["빌 루바노빅"])
    year: int = Field(ge=1900, le=2100,
                      description="출판 연도", examples=[2024])
    tags: list[str] = Field(default_factory=list, description="도서 분류 태그",
                            examples=[["파이썬", "웹 개발"]])
    publisher: Publisher | None = Field(
        default=None,
        description="도서 출판사 정보",
        examples=[{"name": "한빛미디어", "city": "서울"}],
    )  # |는 OR , Publisher 이거나 None

    @field_validator("title","author")
    # @field_validator("author")
    @classmethod
    def strip_title(cls, v: str) -> str:
        v = v.strip()
        if not v:
            raise ValueError("제목은 공백일 수 없습니다")
        return v

    model_config = {
        "json_schema_extra": {
            "examples": [
                {
                    "title": "처음 시작하는 FastAPI",
                    "author": "빌 루바노빅",
                    "year": 2024,
                    "tags": ["python", "web"],
                }
            ]
        }
    }

class BookResponse(BookCreate):
    id: int = Field(description="도서 ID", examples=[3])


class BookUpdate(BaseModel):
    title: str | None = Field(default=None, min_length=1, max_length=100)
    author: str | None = Field(default=None, min_length=1, max_length=50)
    year: int | None = Field(default=None, ge=1900, le=2100)
    tags: list[str] | None = None
    publisher: Publisher | None = None

    @field_validator("title", "author", "year", "tags")
    @classmethod
    def reject_null(cls, v):
        if v is None:
            raise ValueError("이 필드는 null로 비울 수 없습니다")
        return v

    @field_validator("title")
    @classmethod
    def strip_title(cls, v: str) -> str:
        v = v.strip()
        if not v:
            raise ValueError("제목은 공백일 수 없습니다")
        return v


class ReviewCreate(BaseModel):
    book_id: int = Field(description="리뷰 대상 도서 ID", examples=[3])
    rating: int = Field(ge=1, le=5, description="도서 평점", examples=[5])
    comment: str = Field(min_length=1, max_length=200, description="도서 리뷰 내용",
                         examples=["예제가 단계별로 정리되어 있어 실습하기 좋았습니다."])


class ReviewResponse(ReviewCreate):
    id: int = Field(description="리뷰 ID", examples=[1])

# 온도정보 응답객체
class WeatherResponse(BaseModel):
    latitude: float = Field(description="관측 지점 위도", examples=[37.5665])
    logintude: float = Field(description="관측 지점 경도", examples=[126.9780])
    temperature: float = Field(description="현재 기온(섭씨)", examples=[18.3])
    time: str = Field(description="기온 관측 시각", examples=["2026-04-16T14:00"])

#Google Books 도서 검색
class ExternalBook(BaseModel):
    title: str = Field(description="검색 결과 도서 제목", examples=["파이썬 코딩 도장"])
    authors: list[str] = Field(default_factory=list, description="저자 이름 목록",
                               examples=[["남재윤"]])
    published_date: str = Field(default="", description="도서 출판일",
                                examples=["2018-11-30"])
