from elasticsearch import Elasticsearch

from sqlalchemy import func
from sqlalchemy.orm import Session

from modules.courses.course.models import Course
from modules.courses.unit.models import Unit
from modules.users.user_course.models import UserCourse


class SearchRepository:
    def __init__(self, db: Elasticsearch, session: Session) -> None:
        self.db = db
        self.session = session

    def search(
            self,
            index: list[str],
            query: dict,
            offset: int,
            limit: int,
    ):
        return self.db.search(
            index=index,
            ignore_unavailable=True,
            query=query,
            from_=offset,
            size=limit,
            track_total_hits=True,
            source=["id", "name", "title"],
        )

    def student_filter(self, user) -> dict:
        rows = (
            self.session.query(Course.id, Unit.id)
            .join(UserCourse, UserCourse.course_id == Course.id)
            .outerjoin(Unit, (Unit.course_id == Course.id) & Unit.is_active)
            .filter(
                UserCourse.user_id == user.id,
                UserCourse.status == "active",
                UserCourse.expires_at > func.now(),
                Course.is_active,
            )
            .all()
        )
        course_ids = list({course_id for course_id, _ in rows})
        unit_ids = [unit_id for _, unit_id in rows if unit_id is not None]

        allowed = []
        if user.grade_id is not None:
            allowed.append(("grades", "id", [user.grade_id]))
        if course_ids:
            allowed.append(("courses", "id", course_ids))
        if unit_ids:
            allowed.append(("units", "id", unit_ids))
            allowed.append(("lessons", "unit_id", unit_ids))

        filters = []
        for name, field, ids in allowed:
            conditions = [{"term": {"_index": name}}, {"terms": {field: ids}}]
            if name == "lessons":
                conditions.append({"term": {"is_active": True}})
            filters.append({"bool": {"filter": conditions}})

        if not filters:
            return {"match_none": {}}
        return {"bool": {"should": filters, "minimum_should_match": 1}}

    def get_course_user_ids (self, user_id):
        return self.session.query(UserCourse.id).filter(UserCourse.user_id == user_id).all()




__all__ = ["SearchRepository"]
