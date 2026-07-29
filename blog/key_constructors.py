from rest_framework_extensions.key_constructor.constructors import (
    DefaultListKeyConstructor,
    DefaultObjectKeyConstructor,
)


class PostListKeyConstructor(DefaultListKeyConstructor):
    prefix = "post_list"

    def prepare_key(self, key_dict):
        key = super().prepare_key(key_dict)
        return f"{self.prefix}:{key}"


class PostDetailKeyConstructor(DefaultObjectKeyConstructor):
    prefix = "post_detail"

    def prepare_key(self, key_dict):
        key = super().prepare_key(key_dict)
        return f"{self.prefix}:{key}"
