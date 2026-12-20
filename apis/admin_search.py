from fastapi import APIRouter, Depends, HTTPException, Query
from modules.auth.authentication import get_current_user
from modules.auth.authorization import require_admin
from modules.exceptions import EmptySearchError
from modules.search.dependencies import get_search_service
from modules.search.search_service import InvalidSearchError, SearchService
from modules.users.student.models import User

search_router = APIRouter(
    prefix="/api/v1/admin/search",
    tags=["API V1 - Admin search"],
    dependencies=[Depends(require_admin)],
)

@search_router.get("/search")
def search(
    q: str = Query(..., min_length=1),
    page: int = Query(1, ge=1),
    size: int = Query(10, ge=1, le=100),
    user: User = Depends(get_current_user),
    service: SearchService = Depends(get_search_service),
    search_type: str | None = None,
):
    try:
        return service.search(user, q, page, size, search_type)
    except EmptySearchError:
        raise HTTPException(status_code=400, detail="Search is empty")
    except InvalidSearchError as error:
        raise HTTPException(status_code=400, detail=str(error)) from error
