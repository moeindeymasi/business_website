from rest_framework.exceptions import (
    APIException,
)


# =========================================================
# Inventory Exception
# =========================================================

class InventoryException(
    APIException,
):

    status_code = 400

    default_detail = (
        "موجودی کافی نیست."
    )

    default_code = (
        "insufficient_inventory"
    )
