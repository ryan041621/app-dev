from pydantic import BaseModel, Field, field_validator

class Publisher(BaseModel):
    name: str
    city: str = "서울"

class BookCreate(BaseModel):
    title: str = Field(min_length=1, max_length=100)
    author: str = Field(min_length=1, max_length=50)
    year: int = Field(ge=1900, le=2100)
    tags: list[str] = Field(default_factory=list)
    publisher: Publisher | None = None  # |는 OR , Publisher 이거나 None

    @field_validator("title","author")
    # @field_validator("author")
    @classmethod
    def strip_title(cls, v: str) -> str:
        v = v.strip()
        if not v:
            raise ValueError("제목은 공백일 수 없습니다")
        return v

class BookResponse(BookCreate):
    id: int


class ReviewCreate(BaseModel):
    book_id: int
    rating: int = Field(ge=1, le=5)
    comment: str = Field(min_length=1, max_length=200)


class ReviewResponse(ReviewCreate):
    id: int

# 온도정보 응답객체
class WeatherResponse(BaseModel):
    latitude: float
    logintude: float
    temperature: float
    time: str
