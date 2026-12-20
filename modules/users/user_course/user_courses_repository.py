from datetime import timedelta

from sqlalchemy import func, or_, text
from sqlalchemy.dialects.postgresql import insert
from sqlalchemy.orm import Session

from modules.courses.course.models import Course
from modules.users.user_course.models import UserCourse


class UserCourseRepository:

    def __init__(self, db: Session):
        self.db = db

    def get_active_enrollment(
        self,
        user_id: int,
        course_id: int,
    ) -> UserCourse | None:
        return (
            self.db.query(UserCourse)
            .filter(
                UserCourse.user_id == user_id,
                UserCourse.course_id == course_id,
                UserCourse.status == "active",
                UserCourse.expires_at > func.now()

            )
            .first()
        )

    def get_enrollments(self, user_id: int, course_id: int) -> UserCourse | None:
        return self.db.query(UserCourse).filter_by(
            user_id=user_id,
            course_id=course_id,
        ).one_or_none()

    def add_or_renew(self, user_id: int, course_id: int) -> UserCourse:
        enrollment = self.get_enrollments(user_id, course_id)
        now = self.db.query(func.now()).scalar()
        expires_at = now + timedelta(minutes=3)

        if enrollment is None:
            enrollment = UserCourse(
                user_id=user_id,
                course_id=course_id,
                status="active",
                expires_at=expires_at,
            )
            self.db.add(enrollment)

        elif enrollment.status == "expired" or (
                enrollment.expires_at is not None and enrollment.expires_at <= now
        ):
            enrollment.status = "active"
            enrollment.expires_at = expires_at

        self.db.flush()
        return enrollment


    def list_courses_for_student(self, user_id: int) -> list[Course]:
        return (
            self.db.query(Course)
            .join(UserCourse, Course.id == UserCourse.course_id)
            .filter(UserCourse.user_id == user_id , UserCourse.status == "active")
            .all()
        )

    def delete_for_student(self, student_id: int) -> None:
        (
            self.db.query(UserCourse)
            .filter(UserCourse.user_id == student_id)
            .delete(synchronize_session=False)
        )

    def list_expired_courses_for_student(self, student_id: int) -> list[Course]:
        return (
            self.db.query(Course)
            .join(UserCourse, Course.id == UserCourse.course_id)
            .filter(
                UserCourse.user_id == student_id,
                or_(
                    UserCourse.status == "expired",
                    UserCourse.expires_at <= func.now(),
                ),
            )
            .all()
        )

__all__ = ["UserCourseRepository"]
