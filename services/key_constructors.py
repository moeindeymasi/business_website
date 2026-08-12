from rest_framework_extensions.key_constructor.constructors import (
    DefaultListKeyConstructor,
    DefaultObjectKeyConstructor,
)


# =========================================================
# Service List Cache Key
# =========================================================

class ServiceListKeyConstructor(
    DefaultListKeyConstructor,
):

    prefix = (
        "service_list"
    )

    # =====================================================
    # Prepare Key
    # =====================================================

    def prepare_key(
        self,
        key_dict,
    ):

        key = super().prepare_key(
            key_dict,
        )

        return (
            f"{self.prefix}:{key}"
        )


# =========================================================
# Service Detail Cache Key
# =========================================================

class ServiceDetailKeyConstructor(
    DefaultObjectKeyConstructor,
):

    prefix = (
        "service_detail"
    )

    # =====================================================
    # Prepare Key
    # =====================================================

    def prepare_key(
        self,
        key_dict,
    ):

        key = super().prepare_key(
            key_dict,
        )

        return (
            f"{self.prefix}:{key}"
        )
