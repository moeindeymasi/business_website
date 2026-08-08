# ==================================================
# Ckeditor Settings
# ==================================================

CKEDITOR_5_CONFIGS = {
    "default": {
        "toolbar": [
            "heading", "|",
            "bold", "italic", "underline", "|",
            "fontSize",
            "fontColor",
            "fontBackgroundColor",
            "|",
            "alignment",
            "outdent",
            "indent",
            "|",
            "bulletedList",
            "numberedList",
            "|",
            "link",
            "imageUpload",
            "insertTable",
            "|",
            "undo",
            "redo"
        ],

        "height": 300,
        "width": "auto",
        "language": "fa",

        "fontSize": {
            "options": [
                10,
                12,
                14,
                16,
                "default",
                18,
                20,
                24
            ]
        },

        "image": {
            "upload": {
                "types": [
                    "jpeg",
                    "png",
                    "gif",
                    "bmp",
                    "webp"
                ],
                "directory": "blog/content/%Y/%m/"
            }
        }
    }
}

CKEDITOR_5_CUSTOM_CSS = "/static/css/ckeditor.css"
