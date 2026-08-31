from decimal import (
    Decimal,
)


class CheckoutPricingService:

    # =====================================================
    # Calculate For Variant
    # =====================================================

    @classmethod
    def calculate_for_variant(
        cls,
        variant,
        quantity,
    ):

        unit_price = (
            variant.price
        )

        total_price = (
            unit_price
            * quantity
        )

        unit_discount = max(
            variant.price - variant.final_price,
            Decimal("0")
        )

        item_discount_amount = (
            unit_discount * quantity
        )

        return {
            "subtotal": total_price,

            "total_items_discount": item_discount_amount,

            "items": [
                {
                    "variant": variant,

                    "quantity": quantity,

                    "unit_price": unit_price,

                    "discount_amount": item_discount_amount,

                    "total_price": total_price,
                }
            ],
        }

    @staticmethod
    def calculate_items(
        items,
    ):
        subtotal = Decimal("0")
        total_discount = Decimal("0")

        calculated_items = []

        for item in items:
            variant = item["variant"]
            quantity = item["quantity"]

            # قیمت اصلی بدون تخفیف (پایه)
            unit_price = variant.price

            # میزان تخفیف برای یک واحد کالا
            unit_discount = max(
                variant.price - variant.final_price, Decimal("0"))

            # قیمت نهایی برای یک واحد کالا
            unit_final_price = variant.final_price

            # جمع کل قیمت آیتم (قیمت نهایی × تعداد)
            item_total_price = unit_final_price * quantity

            # جمع کل تخفیف این آیتم (تخفیف واحد × تعداد)
            item_discount_amount = unit_discount * quantity

            subtotal += item_total_price
            total_discount += item_discount_amount

            calculated_items.append(
                {
                    "variant": variant,
                    "quantity": quantity,
                    "unit_price": unit_price,
                    "unit_final_price": unit_final_price,
                    "discount_amount": item_discount_amount,
                    "total_price": item_total_price,
                }
            )

        return {
            "items": calculated_items,
            "subtotal": subtotal,
            "total_items_discount": total_discount,
        }

    # =====================================================
    # Calculate Cart
    # =====================================================

    @classmethod
    def calculate(
        cls,
        cart,
        quantities=None,
    ):

        cart_items = (
            cart.items
            .select_related(
                "variant",
                "variant__product",
            )
        )

        items_data = []

        for item in cart_items:

            quantity = item.quantity

            if quantities and item.variant_id in quantities:

                quantity = quantities[item.variant_id]

            if quantity > 0:

                items_data.append(
                    {
                        "variant": item.variant,
                        "quantity": quantity,
                    }
                )

        return cls.calculate_items(
            items=items_data,
        )
