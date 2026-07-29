from rest_framework_extensions.key_constructor.constructors import (
    DefaultListKeyConstructor,
    DefaultObjectKeyConstructor,
)


class ProductListKeyConstructor(DefaultListKeyConstructor):
    prefix = "product_list"

    def prepare_key(self, key_dict):
        key = super().prepare_key(key_dict)
        return f"{self.prefix}:{key}"


class ProductDetailKeyConstructor(DefaultObjectKeyConstructor):
    prefix = "product_detail"

    def prepare_key(self, key_dict):
        key = super().prepare_key(key_dict)
        return f"{self.prefix}:{key}"
