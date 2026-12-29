from pydantic import BaseModel, Field
from sqlalchemy import Enum


class SearchRequest(BaseModel):
    q: str = Field(min_length=1)

    search_type: SearchType | None = None

    grade_id: int | None = Field(default=None, gt=0)
    course_id: int | None = Field(default=None, gt=0)
    unit_id: int | None = Field(default=None, gt=0)
    lesson_id: int | None = Field(default=None, gt=0)
    user_id: int | None = Field(default=None, gt=0)

    status: str | None = None
    is_active: bool | None = None

    page: int = Field(default=1, ge=1)
    size: int = Field(default=10, ge=1, le=100)


class SearchResult(BaseModel):
    id : int
    type : SearchType
    tilte : str
    score : float|None


class SearchResponse(BaseModel):
    results: list[SearchResult]
    total: int
    page: int
    per_page: int
    total_pages: int


class SearchType(str, Enum):
    USERS = "users"
    GRADES = "grades"
    COURSES = "courses"
    UNITS = "units"
    LESSONS = "lessons"
    MATERIALS = "materials"
    USER_COURSES = "user_courses"