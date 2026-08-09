# ============================================================
# CKEDITOR 5
# ============================================================

CKEDITOR_5_CONFIGS = {
    "default": {
        "toolbar": [
            "heading",
            "|",
            "bold",
            "italic",
            "underline",
            "|",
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
            "redo",
        ],

        "height": 300,
        "width": "auto",
        "language": "fa",
    },
}


# ============================================================
# CKEDITOR FILE UPLOAD
# ============================================================

CKEDITOR_5_FILE_UPLOAD_PERMISSION = "staff"

CKEDITOR_5_MAX_FILE_SIZE = 5

CKEDITOR_5_FILE_STORAGE = (
    "core.components.ckeditor_storage.CKEditorStorage"
)

CKEDITOR_5_CUSTOM_CSS = "/static/css/ckeditor.css"
