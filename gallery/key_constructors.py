from rest_framework_extensions.key_constructor.constructors import (
    DefaultListKeyConstructor,
    DefaultObjectKeyConstructor,
)


# =========================================================
# Gallery List Cache Key
# =========================================================

class GalleryListKeyConstructor(
    DefaultListKeyConstructor,
):

    prefix = (
        "gallery_image_list"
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
