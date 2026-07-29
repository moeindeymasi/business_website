# ===================================
# Spectacular Settings
# ===================================

SPECTACULAR_SETTINGS = {
    'TITLE': 'Business Website API',
    'DESCRIPTION': 'API documentation for Business Website project',
    'VERSION': '1.0.0',
    'SECURITY': [{'Bearer': []}],  # JWT رو فعال می‌کنه
    'COMPONENT_SPLIT_REQUEST': True,
    # 'SWAGGER_UI_SETTINGS': {
    #     'deepLinking': True,
    # },

    'SWAGGER_UI_DIST': 'SIDECAR',
    'SWAGGER_UI_FAVICON_HREF': 'SIDECAR',
    'REDOC_DIST': 'SIDECAR',
}
