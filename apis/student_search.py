from fastapi import APIRouter, Depends, HTTPException, Query

from modules.auth.authorization import require_student
from modules.exceptions import EmptySearchError
from modules.search.dependencies import get_search_service
from modules.search.search_service import InvalidSearchError, SearchService
from modules.users.student.models import User

search_router = APIRouter(
    prefix="/api/v1/student/search",
    tags=["API V1 - Student search"],
)


@search_router.post("/search")
def search(
    q: str = Query(..., min_length=1),
    page: int = Query(1, ge=1),
    size: int = Query(10, ge=1, le=100),
    user: User = Depends(require_student),
    service: SearchService = Depends(get_search_service),
    search_type: str | None = None,
):
    try:
        return service.search(user, q, page, size, search_type)
    except EmptySearchError:
        raise HTTPException(status_code=400, detail="Search is empty")
    except InvalidSearchError as error:
        raise HTTPException(status_code=400, detail=str(error)) from error
