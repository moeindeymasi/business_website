from rest_framework.pagination import PageNumberPagination, CursorPagination


class DefaultNumberPagination(PageNumberPagination):
    page_size = 12
    page_size_query_param = "page_size"
    max_page_size = 100


class DefaultCursorPagination(CursorPagination):
    page_size = 12
    page_size_query_param = "page_size"
    max_page_size = 100
    ordering = "-created_date"


class IDSortedCursorPagination(DefaultCursorPagination):
    ordering = "-id"
