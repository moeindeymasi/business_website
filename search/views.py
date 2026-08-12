from django.db.models import (
    Q,
)

from drf_spectacular.utils import (
    extend_schema,
)

from rest_framework.generics import (
    GenericAPIView,
)

from rest_framework.response import (
    Response,
)

from blog.models import (
    Post,
)

from blog.serializers import (
    PostListSerializer,
)

from common.pagination import (
    DefaultNumberPagination,
    DefaultCursorPagination,
)

from products.models import (
    Product,
)

from products.serializers import (
    ProductListSerializer,
)

from services.models import (
    Service,
)

from services.serializers import (
    ServiceListSerializer,
)

from .serializers import (
    SearchQuerySerializer,
)


# =========================================================
# Search
# =========================================================

@extend_schema(
    parameters=[
        SearchQuerySerializer,
    ],
)
class SearchAPIView(
    GenericAPIView,
):

    pagination_class = (
        DefaultNumberPagination
    )

    # =====================================================
    # Queryset
    # =====================================================

    def get_queryset(
        self,
    ):

        return Product.objects.none()

    # =====================================================
    # GET
    # =====================================================

    def get(
        self,
        request,
        *args,
        **kwargs,
    ):

        query_serializer = (
            SearchQuerySerializer(
                data=request.query_params,
            )
        )

        query_serializer.is_valid(
            raise_exception=True,
        )

        query = (
            query_serializer
            .validated_data
            .get(
                "q",
                "",
            )
            .strip()
        )

        search_type = (
            query_serializer
            .validated_data
            .get(
                "type",
            )
        )

        ordering = (
            query_serializer
            .validated_data
            .get(
                "ordering",
                "newest",
            )
        )

        # =================================================
        # Empty Query
        # =================================================

        if not query:

            page = self.paginate_queryset(
                []
            )

            if page is not None:

                return (
                    self
                    .get_paginated_response(
                        page,
                    )
                )

            return Response(
                []
            )

        results = []

        # =================================================
        # Products
        # =================================================

        if search_type in [
            None,
            "product",
        ]:

            products = (
                Product.objects
                .filter(
                    is_active=True,
                )
                .filter(
                    Q(
                        title__icontains=query,
                    )
                    |
                    Q(
                        short_description__icontains=query,
                    )
                    |
                    Q(
                        description__icontains=query,
                    )
                    |
                    Q(
                        categories__name__icontains=query,
                    )
                    |
                    Q(
                        variants__sku__icontains=query,
                    )
                    |
                    Q(
                        variants__option_values__value__icontains=query,
                    )
                )
                .distinct()
                .prefetch_related(
                    "images",
                )
            )

            # ---------------------------------------------
            # Ordering
            # ---------------------------------------------

            if ordering == "newest":

                products = (
                    products
                    .order_by(
                        "-created_date",
                    )
                )

            else:

                products = (
                    products
                    .order_by(
                        "created_date",
                    )
                )

            # ---------------------------------------------
            # Serialize
            # ---------------------------------------------

            for product in ProductListSerializer(
                products,
                many=True,
                context={
                    "request": request,
                },
            ).data:

                product["type"] = (
                    "product"
                )

                results.append(
                    product
                )

        # =================================================
        # Services
        # =================================================

        if search_type in [
            None,
            "service",
        ]:

            services = (
                Service.objects
                .filter(
                    is_active=True,
                )
                .filter(
                    Q(
                        title__icontains=query,
                    )
                    |
                    Q(
                        short_description__icontains=query,
                    )
                    |
                    Q(
                        description__icontains=query,
                    )
                )
                .prefetch_related(
                    "images",
                )
            )

            # ---------------------------------------------
            # Ordering
            # ---------------------------------------------

            if ordering == "newest":

                services = (
                    services
                    .order_by(
                        "-created_date",
                    )
                )

            else:

                services = (
                    services
                    .order_by(
                        "created_date",
                    )
                )

            # ---------------------------------------------
            # Serialize
            # ---------------------------------------------

            for service in ServiceListSerializer(
                services,
                many=True,
                context={
                    "request": request,
                },
            ).data:

                service["type"] = (
                    "service"
                )

                results.append(
                    service
                )

        # =================================================
        # Posts
        # =================================================

        if search_type in [
            None,
            "post",
        ]:

            posts = (
                Post.objects
                .filter(
                    is_published=True,
                )
                .filter(
                    Q(
                        title__icontains=query,
                    )
                    |
                    Q(
                        short_content__icontains=query,
                    )
                    |
                    Q(
                        content__icontains=query,
                    )
                )
            )

            # ---------------------------------------------
            # Ordering
            # ---------------------------------------------

            if ordering == "newest":

                posts = (
                    posts
                    .order_by(
                        "-published_date",
                    )
                )

            else:

                posts = (
                    posts
                    .order_by(
                        "published_date",
                    )
                )

            # ---------------------------------------------
            # Serialize
            # ---------------------------------------------

            for post in PostListSerializer(
                posts,
                many=True,
                context={
                    "request": request,
                },
            ).data:

                post["type"] = (
                    "post"
                )

                results.append(
                    post
                )

        # =================================================
        # Pagination
        # =================================================

        page = self.paginate_queryset(
            results
        )

        if page is not None:

            return (
                self
                .get_paginated_response(
                    page,
                )
            )

        return Response(
            results
        )
