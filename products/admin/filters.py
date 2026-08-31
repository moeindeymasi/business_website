from django.contrib import (
    admin,
)

from ..models.options import (
    ProductOption,
)


# =========================================================
# Product Option Filter
# =========================================================


class ProductOptionFilter(
    admin.SimpleListFilter,
):

    title = "گزینه‌های محصول"

    parameter_name = "product_option_value"

    template = (
        "admin/filters/"
        "product_option_filter.html"
    )

    # =====================================================
    # Init
    # =====================================================

    def __init__(
        self,
        request,
        params,
        model,
        model_admin,
    ):

        super().__init__(
            request,
            params,
            model,
            model_admin,
        )

        self.request = request

    # =====================================================
    # Lookups
    # =====================================================

    def lookups(
        self,
        request,
        model_admin,
    ):

        #  Django برای اینکه Filter را در sidebar
        #  نمایش دهد، باید حداقل یک lookup داشته باشد.
        #
        #  Rendering واقعی را خودمان در template
        #  انجام می‌دهیم.

        return [
            (
                "product-options",
                "گزینه‌های محصول",
            ),
        ]

    # =====================================================
    # Always Show Filter
    # =====================================================

    def has_output(
        self,
    ):

        return True

    # =====================================================
    # Selected Values
    # =====================================================

    def get_selected_values(
        self,
    ):

        return [
            str(value)
            for value in self.request.GET.getlist(
                self.parameter_name,
            )
        ]

    # =====================================================
    # Choices
    # =====================================================

    def choices(
        self,
        changelist,
    ):

        selected_values = (
            self.get_selected_values()
        )

        options = (
            ProductOption.objects
            .prefetch_related(
                "values",
            )
            .all()
        )

        for option in options:

            values = []

            option_value_ids = []

            for value in option.values.all():

                count = (
                    changelist.root_queryset
                    .filter(
                        variants__option_values=value,
                    )
                    .distinct()
                    .count()
                )

                value_id = str(
                    value.id,
                )

                option_value_ids.append(
                    value_id,
                )

                selected = (
                    value_id
                    in selected_values
                )

                # -------------------------------------
                # Add this value
                # -------------------------------------

                new_selected_values = (
                    selected_values.copy()
                )

                if value_id not in new_selected_values:

                    new_selected_values.append(
                        value_id,
                    )

                query_string = (
                    changelist
                    .get_query_string(
                        {
                            self.parameter_name:
                                new_selected_values,
                        }
                    )
                )

                values.append(
                    {
                        "id": value_id,
                        "value": value.value,
                        "selected": selected,
                        "count": count,
                        "query_string": query_string,
                    }
                )

            if not values:

                continue

            # -----------------------------------------
            # Remove all values of this option
            # -----------------------------------------

            remaining_values = [
                value_id
                for value_id in selected_values
                if value_id
                not in option_value_ids
            ]

            clear_query_string = (
                changelist
                .get_query_string(
                    {
                        self.parameter_name:
                            remaining_values,
                    }
                )
            )

            # -----------------------------------------
            # Option selected state
            # -----------------------------------------

            option_selected = any(
                value_id in selected_values
                for value_id in option_value_ids
            )

            yield {
                "option": option,
                "values": values,
                "selected": option_selected,
                "clear_query_string": (
                    clear_query_string
                ),
            }

    # =====================================================
    # Queryset
    # =====================================================

    def queryset(
        self,
        request,
        queryset,
    ):

        selected_values = [
            int(value_id)
            for value_id in (
                request.GET.getlist(
                    self.parameter_name,
                )
            )
            if value_id.isdigit()
        ]

        if not selected_values:

            return queryset

        options = (
            ProductOption.objects
            .prefetch_related(
                "values",
            )
            .filter(
                values__id__in=selected_values,
            )
            .distinct()
        )

        # =================================================
        # AND between options
        # OR between values of same option
        # =================================================

        for option in options:

            option_value_ids = (
                option.values
                .filter(
                    id__in=selected_values,
                )
                .values_list(
                    "id",
                    flat=True,
                )
            )

            queryset = (
                queryset
                .filter(
                    variants__option_values__id__in=(
                        option_value_ids
                    ),
                )
                .distinct()
            )

        return queryset
