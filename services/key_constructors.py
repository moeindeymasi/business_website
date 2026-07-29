from rest_framework_extensions.key_constructor.constructors import (
    DefaultListKeyConstructor,
    DefaultObjectKeyConstructor,
)


class ServiceListKeyConstructor(DefaultListKeyConstructor):
    prefix = "service_list"

    def prepare_key(self, key_dict):
        key = super().prepare_key(key_dict)
        return f"{self.prefix}:{key}"


class ServiceDetailKeyConstructor(DefaultObjectKeyConstructor):
    prefix = "service_detail"

    def prepare_key(self, key_dict):
        key = super().prepare_key(key_dict)
        return f"{self.prefix}:{key}"
