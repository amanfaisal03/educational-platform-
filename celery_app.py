from celery import Celery
from celery.schedules import crontab

from Config import settings

celery_app = Celery(
    "course_subscriptions",
    broker=settings.CELERY_BROKER_URL,
    backend=settings.CELERY_RESULT_BACKEND,
    include=["modules.task.course_subscription"],
)

celery_app.conf.update(
    timezone="Asia/Amman",
    beat_schedule={
        "expire-course-enrollments": {
            "task": "courses.expire_due_enrollments",
            # "schedule": crontab(hour=0, minute=0),
            "schedule": 60.0,
        },
    },
)
