document.addEventListener("DOMContentLoaded", () => {

    const formatNumberInput = (input) => {

        const format = (value) => {
            const digits = value.replace(/\D/g, "");

            if (!digits) {
                return "";
            }

            return Number(digits).toLocaleString("en-US");
        };

        input.value = format(input.value);

        input.addEventListener("input", () => {

            const cursorPosition = input.selectionStart;
            const oldLength = input.value.length;

            input.value = format(input.value);

            const newLength = input.value.length;

            const newCursorPosition =
                cursorPosition + (newLength - oldLength);

            input.setSelectionRange(
                newCursorPosition,
                newCursorPosition,
            );
        });

        input.form?.addEventListener("submit", () => {
            input.value = input.value.replace(/,/g, "");
        });
    };


    // =====================================================
    // Existing inputs
    // =====================================================

    document
        .querySelectorAll(
            'input[data-thousands-separator="true"]'
        )
        .forEach(formatNumberInput);


    // =====================================================
    // Dynamically added inline forms
    // =====================================================

    document.addEventListener(
        "formset:added",
        (event) => {

            event.target
                .querySelectorAll(
                    'input[data-thousands-separator="true"]'
                )
                .forEach(formatNumberInput);

        }
    );

});