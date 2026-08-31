from django import forms


class ThousandsSeparatorNumberInputForm(
    forms.TextInput,
):

    class Media:
        js = (
            "admin/js/thousands_separator.js",
        )

    def __init__(
        self,
        attrs=None,
    ):
        attrs = attrs or {}

        attrs.update(
            {
                "data-thousands-separator": "true",
            }
        )

        super().__init__(
            attrs=attrs,
        )
