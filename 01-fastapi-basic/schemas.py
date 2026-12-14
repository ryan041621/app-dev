from pydantic import BaseModel, Field, field_validator

class Publisher(BaseModel):
    name: str = Field(description="출판사명", examples=["한빛미디어"])
    city: str = Field(default="서울", description="출판사 소재 도시", examples=["서울"])

class BookCreate(BaseModel):
    title: str = Field(
        min_length=1,
        max_length=100,
        description="도서 제목",
        examples=["처음 시작하는 FastAPI"],
    )
    year: int = Field(
        ge=1900, le=2100, description="출판 연도", examples=[2024]
    )
    author: str = Field(
        min_length=1, max_length=50, description="저자명", examples=["빌 루바노빅"]
    )
    tags: list[str] = Field(
        default_factory=list, description="도서 태그 목록", examples=[["파이썬", "웹 개발"]]
    )
    publisher: Publisher | None = Field(
        default=None,
        description="출판사 정보",
        examples=[{"name": "한빛미디어", "city": "서울"}],
    )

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
                    "tags": ["파이썬", "웹 개발"],
                    "publisher": {"name": "한빛미디어", "city": "서울"},
                }
            ]
        }
    }




class BookResponse(BookCreate):
    id: int = Field(description="도서 식별 번호", examples=[101])


class ReviewCreate(BaseModel):
    book_id: int = Field(description="도서 식별 번호", examples=[101])
    rating: int = Field(ge=1, le=5, description="도서 평점", examples=[5])
    comment: str = Field(
        min_length=1,
        max_length=200,
        description="서평 내용",
        examples=["예제를 따라 하면서 도서 검색 API를 쉽게 만들었어요."],
    )


class ReviewResponse(ReviewCreate):
    id: int = Field(description="서평 식별 번호", examples=[203])

# 온도정보 응답객체
class WeatherResponse(BaseModel):
    latitude: float = Field(description="관측 지점 위도", examples=[37.5665])
    logintude: float = Field(description="관측 지점 경도", examples=[126.978])
    temperature: float = Field(description="기온(섭씨)", examples=[21.5])
    time: str = Field(description="관측 시각", examples=["2026-05-15T14:00"])

# Google books 도서검색
class ExternalBook(BaseModel):
    title: str = Field(description="도서 제목", examples=["채식주의자"])
    authors: list[str] = Field(
        default_factory=list, description="저자명 목록", examples=[["한강"]]
    )
    published_date: str = Field(
        default="", description="출판일", examples=["2007-10-30"]
    )
