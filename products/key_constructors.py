from rest_framework_extensions.key_constructor.constructors import (
    DefaultListKeyConstructor,
    DefaultObjectKeyConstructor,
)


# =========================================================
# Product List Cache Key
# =========================================================

class ProductListKeyConstructor(
    DefaultListKeyConstructor,
):

    prefix = (
        "product_list"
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
# Product Detail Cache Key
# =========================================================

class ProductDetailKeyConstructor(
    DefaultObjectKeyConstructor,
):

    prefix = (
        "product_detail"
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
# Product Review List Cache Key
# =========================================================


class ProductReviewListKeyConstructor(
    DefaultListKeyConstructor,
):

    prefix = (
        "product_review_list"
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
# Product Question List Cache Key
# =========================================================


class ProductQuestionListKeyConstructor(
    DefaultListKeyConstructor,
):

    prefix = (
        "product_question_list"
    )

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
