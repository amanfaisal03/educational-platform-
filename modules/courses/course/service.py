
from modules.courses.course.course_repository import CourseRepository
from modules.courses.course.models import Course
from modules.exceptions import CourseAlreadyExistsError, CourseNotFoundError, EmptyTitleError
from modules.pagination import pagination

class CourseService:
    def __init__(self, courses: CourseRepository):
        self.courses = courses

    def list_courses(self) -> list[Course]:
        return self.courses.list_courses()

    def list_courses_paginated(
        self, page: int, per_page: int, *,
        search: str = "", grade_id: int | None = None,
    ) -> tuple[list[Course], int, int]:
        total = self.courses.count_courses(search=search, grade_id=grade_id)
        page, total_pages, offset =pagination.calculate_pagination(
            total, page, per_page
        )
        courses = self.courses.list_courses(
            limit=per_page,
            offset=offset,
            search=search,
            grade_id=grade_id,
        )
        return courses, page, total_pages

    def get_course(self, course_id: int) -> Course:
        course = self.courses.get_course_by_id(course_id)
        if course is None:
            raise CourseNotFoundError(course_id)
        return course

    def get_course_for_player(self, course_id: int) -> Course:
        course = self.courses.get_course_for_player(course_id)
        if course is None:
            raise CourseNotFoundError(course_id)
        return course

    def create_course(self,grade_id:int, name: str ) -> Course:
        normalized_name = name.strip()
        if not normalized_name:
            raise EmptyTitleError()
        if self.courses.get_course_by_name(normalized_name) is not None:
            raise CourseAlreadyExistsError(normalized_name)
        return self.courses.add_course(normalized_name,grade_id)

    def deactivate_course(self, course_id: int) -> None:
        course = self.get_course(course_id)
        self.courses.deactivate_course(course)


__all__ = ["CourseService"]
