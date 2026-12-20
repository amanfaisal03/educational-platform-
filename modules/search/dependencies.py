from fastapi import Depends, Request
from sqlalchemy.orm import Session

from modules.database import get_db_session

from modules.search.search_repository import SearchRepository
from modules.search.search_service import SearchService


def get_search_service(request: Request, session: Session = Depends(get_db_session)) -> SearchService:
    db = request.app.state.elasticsearch
    repository = SearchRepository(db, session)

    return SearchService(repository)