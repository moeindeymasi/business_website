from rest_framework_extensions.key_constructor.constructors import (
    DefaultListKeyConstructor,
    DefaultObjectKeyConstructor,
)


# =========================================================
# Post List Cache Key
# =========================================================

class PostListKeyConstructor(
    DefaultListKeyConstructor,
):

    prefix = "post_list"

    def prepare_key(
        self,
        key_dict,
    ):

        key = super().prepare_key(
            key_dict
        )

        return (
            f"{self.prefix}:{key}"
        )


# =========================================================
# Post Detail Cache Key
# =========================================================

class PostDetailKeyConstructor(
    DefaultObjectKeyConstructor,
):

    prefix = "post_detail"

    def prepare_key(
        self,
        key_dict,
    ):

        key = super().prepare_key(
            key_dict
        )

        return (
            f"{self.prefix}:{key}"
        )


# =========================================================
# Post Comment List Cache Key
# =========================================================

class PostCommentListKeyConstructor(
    DefaultListKeyConstructor,
):

    prefix = "post_comment_list"

    def prepare_key(
        self,
        key_dict,
    ):

        key = super().prepare_key(
            key_dict
        )

        return (
            f"{self.prefix}:{key}"
        )
