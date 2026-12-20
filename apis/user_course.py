from fastapi import APIRouter, Depends, HTTPException, Query, Request
from fastapi.responses import HTMLResponse
from fastapi.templating import Jinja2Templates
from starlette import status
from starlette.responses import RedirectResponse

from modules.auth.authorization import require_student
from modules.auth.services import (
    get_course_service,
    get_enrollment_service,
    get_unit_service, get_lesson_service,
)
from modules.courses.lesson.service import LessonService
from modules.courses.unit.service import UnitService
from modules.users.student.models import User
from modules.courses.course.service import CourseService
from modules.users.user_course.enrollment_service import EnrollmentService
from modules.exceptions import CourseAccessDeniedError, CourseNotFoundError, UnitNotFoundError



student_courses_router = APIRouter(
    prefix="/api/v1/student",
    tags=["APi V1 - Student courses"],
    dependencies=[Depends(require_student)],
)

templates = Jinja2Templates(directory="templates")

@student_courses_router.get("/allcourses", response_class=HTMLResponse)
def display_all_courses(
    request: Request,
    page: int = Query(1, ge=1),
    q: str = "",
    student: User = Depends(require_student),
    service: CourseService = Depends(get_course_service),
):
    search = q.strip()
    grade_id = student.grade_id
    courses, total_pages = [], 1
    if grade_id is not None:
        courses, page, total_pages = service.list_courses_paginated(
            page, per_page=10, search=search, grade_id=grade_id
        )
    return templates.TemplateResponse(
        request=request,
        name="student/allcourses.html",
        context={
            "courses": courses,
            "page": page,
            "total_pages": total_pages,
            "search": search,
            "grade_id": grade_id,
        },
    )


@student_courses_router.get("/mycourses", response_class=HTMLResponse)
def display_my_courses(
    request: Request,
    student: User = Depends(require_student),
    enrollment_service: EnrollmentService = Depends(get_enrollment_service),
    course_service: CourseService = Depends(get_course_service),
):
    enrolled_courses = enrollment_service.list_courses_for_student(student.id)
    expired_course = enrollment_service.list_expired_courses_for_student(student.id)
    return templates.TemplateResponse(
        request=request,
        name="student/mycourses.html",
        context={
            "courses": course_service.list_courses(),
            "enrolled_course_ids": {course.id for course in enrolled_courses},
            "expired_course_ids":{course.id for course in expired_course},
        },
    )


@student_courses_router.post("/buy-course/{course_id}")
def buy_course(
    course_id: int,
    student: User = Depends(require_student),
    service: EnrollmentService = Depends(get_enrollment_service),
):
    try:
        service.buy_course(student.id, course_id)
    except CourseNotFoundError:
        raise HTTPException(status_code=404, detail="Course not found")
    return RedirectResponse(
        "/api/v1/student/mycourses",
        status_code=status.HTTP_303_SEE_OTHER,
    )

@student_courses_router.get("/courses/{course_id}/units", response_class=HTMLResponse)
def display_course_units(
    request: Request,
    course_id: int,
    service: CourseService = Depends(get_course_service),
    unit_service: UnitService = Depends(get_unit_service),
    page : int = Query(1, ge=1),

):
    try:
        course = service.get_course(course_id)
        unit, page , total_pages,=unit_service.get_units_by_course_id_paginated(course.id , page=page , per_page=6)
    except CourseNotFoundError:
        raise HTTPException(status_code=404, detail="Course not found")
    return templates.TemplateResponse(
        request=request,
        name="student/units.html",
        context={
            "course": course,
            "units": unit,
            "page": page,
            "total_pages": total_pages,
        },
    )


@student_courses_router.get("/units/{unit_id}/lessons", response_class=HTMLResponse)
def display_student_unit_lessons(
    request: Request,
    unit_id: int,
    student: User = Depends(require_student),
    service: LessonService = Depends(get_lesson_service),
    page: int = Query(1, ge=1),
):
    per_page = 10
    try:
        lessons, page, total_pages = service.get_student_lessons_paginated(
            unit_id=unit_id, student_id=student.id, page=page, per_page=per_page,
        )
    except CourseAccessDeniedError:
        raise HTTPException(status_code=403, detail="Course enrollment required")
    except UnitNotFoundError:
        raise HTTPException(status_code=404, detail="Unit not found")

    return templates.TemplateResponse(
        request=request,
        name="student/lessons.html",
        context={
            "lessons": lessons,
            "page": page,
            "total_pages": total_pages,
            "per_page": per_page,
        },
    )
