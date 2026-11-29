from typing import Protocol

from modules.courses.course.models import Course
from modules.users.user_course.models import UserCourse
from modules.exceptions import CourseNotFoundError


class CourseLookup(Protocol):
    def get_course_by_id(self, course_id: int) -> Course | None:
        ...

class EnrollmentStore(Protocol):
    def add_or_renew(self, user_id: int, course_id: int) -> UserCourse:
        ...

    def list_courses_for_student(self, user_id: int) -> list[Course]:
        ...

    def list_expired_courses_for_student(self, user_id: int) -> list[Course]:
        ...


class EnrollmentService:
    def __init__(
        self,
        courses: CourseLookup,
        enrollments: EnrollmentStore,
    ) -> None:
        self.courses = courses
        self.enrollments = enrollments

    def buy_course(self, user_id: int, course_id: int) -> UserCourse:
        if self.courses.get_course_by_id(course_id) is None:
            raise CourseNotFoundError(course_id)

        return self.enrollments.add_or_renew(user_id, course_id)

    def list_courses_for_student(self, user_id: int) -> list[Course]:
        return self.enrollments.list_courses_for_student(user_id)

    def list_expired_courses_for_student(self, user_id: int) -> list[Course]:
        return self.enrollments.list_expired_courses_for_student(user_id)

__all__ = ["CourseLookup", "EnrollmentStore", "EnrollmentService"]
