from django.contrib import admin
from .models import SiteSetting, HeroSlider, StaticPage, FAQ, SocialMedia
from django.utils.html import format_html
from common.admin.audit import AuditAdmin
from common.admin.mixins import JalaliDateAdminMixin

admin.site.site_header = "پنل مدیریت فروشگاه"
admin.site.site_title = "مدیریت فروشگاه"
admin.site.index_title = "به پنل مدیریت خوش آمدید"


@admin.register(SiteSetting)
class SiteSettingAdmin(JalaliDateAdminMixin, AuditAdmin):
    object_name = "SITE_SETTINGS"

    list_display = ("site_name", "phone", "email")

    readonly_fields = (
        "jalali_created_date",
        "jalali_updated_date",
    )

    fieldsets = (
        ("اطلاعات سایت", {
            "fields": (
                "site_name",
                "logo",
                "favicon",
            )
        }),
        ("اطلاعات تماس", {
            "fields": (
                "phone",
                "email",
                "address",
            )
        }),
        ("SEO", {
            "fields": (
                "seo_title",
                "seo_description",
            )
        }),
        ("تاریخ‌ها", {
            "fields": (
                "jalali_created_date",
                "jalali_updated_date",
            )
        }),
    )

    # فیلد ها موقع add
    def get_fieldsets(self, request, obj=None):
        if obj is None:  # صفحه Add
            return (
                ("اطلاعات سایت", {
                    "fields": (
                        "site_name",
                        "logo",
                        "favicon",
                    )
                }),
                ("اطلاعات تماس", {
                    "fields": (
                        "phone",
                        "email",
                        "address",
                    )
                }),
                ("SEO", {
                    "fields": (
                        "seo_title",
                        "seo_description",
                    )
                }),
            )

        return super().get_fieldsets(request, obj)

    def has_add_permission(self, request):
        return (not SiteSetting.objects.exists() and request.user.is_superuser)

    def has_delete_permission(self, request, obj=None):
        return request.user.is_superuser

    def has_change_permission(self, request, obj=None):
        return request.user.is_superuser

    def has_view_permission(self, request, obj=None):
        return request.user.is_superuser

    def has_module_permission(self, request):
        return request.user.is_superuser


@admin.register(HeroSlider)
class HeroSliderAdmin(JalaliDateAdminMixin, AuditAdmin):
    object_name = "HERO_SLIDER"

    list_display = (
        "title",
        'image_preview',
        "order",
        "is_active",
    )

    search_fields = (
        "title",
    )

    list_filter = (
        "is_active",
    )

    ordering = (
        "order",
    )

    readonly_fields = (
        "jalali_created_date",
        "jalali_updated_date",
        'image_preview',
        'large_image_preview',
    )

    fieldsets = (
        ("اطلاعات اسلایدر", {
            "fields": (
                'large_image_preview',
                "title",
                "subtitle",
                "image",
                "alt",
            )
        }),
        ("دکمه", {
            "fields": (
                "button_text",
                "button_url",
            )
        }),
        ("تنظیمات", {
            "fields": (
                "order",
                "is_active",
            )
        }),
        ("تاریخ‌ها", {
            "fields": (
                "jalali_created_date",
                "jalali_updated_date",
            )
        }),
    )

    @admin.display(description="عکس")
    def image_preview(self, obj):
        if obj.image:
            return format_html(
                '<img src="{}" width="80">',
                obj.image.url
            )
        return "-"

    @admin.display(description="پیش نمایش")
    def large_image_preview(self, obj):
        image = obj.image

        if not image:
            return "-"

        return format_html(
            '''
            <a href="{0}" target="_blank">
                <img src="{0}" width="240"
                    style="border:1px solid #ddd;border-radius:8px;">
            </a>
            ''',
            image.url,
        )

    # فیلد ها موقع add
    def get_fieldsets(self, request, obj=None):
        if obj is None:  # صفحه Add
            return (
                ("اطلاعات اسلایدر", {
                    "fields": (
                        "title",
                        "subtitle",
                        "image",
                        "alt",
                    )
                }),
                ("دکمه", {
                    "fields": (
                        "button_text",
                        "button_url",
                    )
                }),
                ("تنظیمات", {
                    "fields": (
                        "order",
                        "is_active",
                    )
                }),
            )

        return super().get_fieldsets(request, obj)

    def has_add_permission(self, request):
        return request.user.is_superuser

    def has_delete_permission(self, request, obj=None):
        return request.user.is_superuser

    def has_change_permission(self, request, obj=None):
        return request.user.is_superuser

    def has_view_permission(self, request, obj=None):
        return request.user.is_superuser

    def has_module_permission(self, request):
        return request.user.is_superuser


@admin.register(StaticPage)
class StaticPageAdmin(JalaliDateAdminMixin, AuditAdmin):
    object_name = "STATIC_PAGE"

    list_display = (
        "title",
        "is_active",
    )

    search_fields = (
        "title",
    )

    list_filter = (
        "is_active",
    )

    readonly_fields = (
        "slug",
        "jalali_created_date",
        "jalali_updated_date",
    )

    fieldsets = (
        ("اطلاعات صفحه", {
            "fields": (
                "title",
                "slug",
                "content",
            )
        }),
        ("تنظیمات", {
            "fields": (
                "is_active",
            )
        }),
        ("تاریخ‌ها", {
            "fields": (
                "jalali_created_date",
                "jalali_updated_date",
            )
        }),
    )

    # فیلد ها موقع add
    def get_fieldsets(self, request, obj=None):
        if obj is None:  # صفحه Add
            return (
                ("اطلاعات صفحه", {
                    "fields": (
                        "title",
                        "content",
                    )
                }),
                ("تنظیمات", {
                    "fields": (
                        "is_active",
                    )
                }),
            )

        return super().get_fieldsets(request, obj)

    def has_add_permission(self, request):
        return request.user.is_superuser

    def has_delete_permission(self, request, obj=None):
        return request.user.is_superuser

    def has_change_permission(self, request, obj=None):
        return request.user.is_superuser

    def has_view_permission(self, request, obj=None):
        return request.user.is_superuser

    def has_module_permission(self, request):
        return request.user.is_superuser


@admin.register(FAQ)
class FAQAdmin(JalaliDateAdminMixin, AuditAdmin):
    object_name = "FAQ"

    list_display = (
        "question",
        "order",
        "is_active",
    )

    search_fields = (
        "question",
    )

    list_filter = (
        "is_active",
    )

    ordering = (
        "order",
    )

    readonly_fields = (
        "jalali_created_date",
        "jalali_updated_date",
    )

    fieldsets = (
        ("سؤال", {
            "fields": (
                "question",
                "answer",
            )
        }),
        ("تنظیمات", {
            "fields": (
                "order",
                "is_active",
            )
        }),
        ("تاریخ‌ها", {
            "fields": (
                "jalali_created_date",
                "jalali_updated_date",
            )
        }),
    )

    # فیلد ها موقع add
    def get_fieldsets(self, request, obj=None):
        if obj is None:  # صفحه Add
            return (
                ("سؤال", {
                    "fields": (
                        "question",
                        "answer",
                    )
                }),
                ("تنظیمات", {
                    "fields": (
                        "order",
                        "is_active",
                    )
                }),
            )

        return super().get_fieldsets(request, obj)

    def has_add_permission(self, request):
        return request.user.is_superuser

    def has_delete_permission(self, request, obj=None):
        return request.user.is_superuser

    def has_change_permission(self, request, obj=None):
        return request.user.is_superuser

    def has_view_permission(self, request, obj=None):
        return request.user.is_superuser

    def has_module_permission(self, request):
        return request.user.is_superuser


@admin.register(SocialMedia)
class SocialMediaAdmin(JalaliDateAdminMixin, AuditAdmin):
    object_name = "SOCIAL_MEDIA"

    list_display = (
        "platform",
        "url",
        "order",
        "is_active",
    )

    search_fields = (
        "platform",
    )

    list_filter = (
        "is_active",
    )

    ordering = (
        "order",
    )

    readonly_fields = (
        "jalali_created_date",
        "jalali_updated_date",
    )

    fieldsets = (
        ("شبکه اجتماعی", {
            "fields": (
                "platform",
                "url",
                "icon",
            )
        }),
        ("تنظیمات", {
            "fields": (
                "order",
                "is_active",
            )
        }),
        ("تاریخ‌ها", {
            "fields": (
                "jalali_created_date",
                "jalali_updated_date",
            )
        }),
    )

    # فیلد ها موقع add
    def get_fieldsets(self, request, obj=None):
        if obj is None:  # صفحه Add
            return (
                ("شبکه اجتماعی", {
                    "fields": (
                        "platform",
                        "url",
                        "icon",
                    )
                }),
                ("تنظیمات", {
                    "fields": (
                        "order",
                        "is_active",
                    )
                }),
            )

        return super().get_fieldsets(request, obj)

    def has_add_permission(self, request):
        return request.user.is_superuser

    def has_delete_permission(self, request, obj=None):
        return request.user.is_superuser

    def has_change_permission(self, request, obj=None):
        return request.user.is_superuser

    def has_view_permission(self, request, obj=None):
        return request.user.is_superuser

    def has_module_permission(self, request):
        return request.user.is_superuser
