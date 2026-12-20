from modules.users.user_course.models import UserCourse
from sqlalchemy import func, update
from celery_app import celery_app
from modules.database import SessionLocal


@celery_app.task(name="courses.expire_due_enrollments")
def expire_due_enrollments():
    enrollments = UserCourse.__table__
    with SessionLocal.begin() as db:
        db.execute(
            update(enrollments)
            .where(
                enrollments.c.status == "active",
                enrollments.c.expires_at <= func.now(),
            )
            .values(status="expired")
        )
