from math import ceil

from modules.exceptions import EmptySearchError
from modules.search.search_repository import SearchRepository


MAX_RESULTS = 10_000


class InvalidSearchError(ValueError):
    pass


class SearchService:
    def __init__(self, repository: SearchRepository):
        self.repository = repository

    def search(
        self,
        user,
        search: str,
        page: int = 1,
        per_page: int = 10,
        search_type: str | None = None,
    ):
        if user.role not in ("admin", "student"):
            raise PermissionError("Unauthorized role")

        indexes = ["grades", "courses", "units", "lessons"]
        if user.role == "admin":
            indexes.extend(["users", "materials"])
        search = search.strip()

        if not search:
            raise EmptySearchError

        if page < 1 or not 1 <= per_page <= 100:
            raise InvalidSearchError("Invalid pagination")

        if search_type is not None:
            if search_type not in indexes:
                raise InvalidSearchError("Invalid search type")

            indexes = [search_type]

        offset = (page - 1) * per_page

        if offset >= MAX_RESULTS:
            raise InvalidSearchError("Only the first 10,000 results are available")

        query = {
            "multi_match": {
                "query": search,
                "fields": ["name", "title"],
                "fuzziness": "AUTO",
            }
        }

        if user.role == "student":
            access = self.repository.student_filter(user)
            query = {"bool": {"must": query, "filter": access}}

        response = self.repository.search(
            index=indexes,
            query=query,
            offset=offset,
            limit=min(per_page, MAX_RESULTS - offset),
        )

        total = response["hits"]["total"]["value"]
        total_pages = ceil(min(total, MAX_RESULTS) / per_page)

        results = []

        for hit in response["hits"]["hits"]:
            source = hit["_source"]

            results.append({
                "id": source.get("id"),
                "type": hit["_index"],
                "title": source.get("name") or source.get("title"),
                "score": hit["_score"],
            })

        return {
            "results": results,
            "total": total,
            "page": page,
            "per_page": per_page,
            "total_pages": total_pages,
        }



__all__=["SearchService"]