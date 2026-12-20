from elasticsearch import Elasticsearch

from Config import settings


def create_search_client() -> Elasticsearch:
    return Elasticsearch(settings.elasticsearch_url, request_timeout=10)


__all__=['create_search_client']