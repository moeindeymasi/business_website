from .models import (
    FAQ,
    HeroSlider,
    SiteSetting,
    SocialMedia,
    StaticPage,
)

from rest_framework import (
    serializers,
)


# =========================================================
# Site Setting
# =========================================================

class SiteSettingDetailSerializer(
    serializers.ModelSerializer,
):

    class Meta:
        model = SiteSetting

        fields = (
            "site_name",
            "logo",
            "favicon",
            "phone",
            "email",
            "address",
            "seo_title",
            "seo_description",
        )


# =========================================================
# Hero Slider
# =========================================================

class HeroSliderListSerializer(
    serializers.ModelSerializer,
):

    class Meta:
        model = HeroSlider

        fields = (
            "id",
            "title",
            "subtitle",
            "alt",
            "button_text",
            "button_url",
            "image",
            "order",
            "url",
        )


# =========================================================
# Static Page List
# =========================================================

class StaticPageListSerializer(
    serializers.ModelSerializer,
):

    url = serializers.SerializerMethodField()

    class Meta:
        model = StaticPage

        fields = (
            "title",
            "slug",
            "url",
        )

    # =====================================================
    # URL
    # =====================================================

    def get_url(
        self,
        obj,
    ):

        request = self.context.get(
            "request"
        )

        return request.build_absolute_uri(
            obj.get_absolute_url()
        )


# =========================================================
# Static Page Detail
# =========================================================

class StaticPageDetailSerializer(
    serializers.ModelSerializer,
):

    class Meta:
        model = StaticPage

        fields = (
            "title",
            "slug",
            "content",
        )


# =========================================================
# FAQ
# =========================================================

class FAQListSerializer(
    serializers.ModelSerializer,
):

    class Meta:
        model = FAQ

        fields = (
            "id",
            "question",
            "answer",
            "order",
        )


# =========================================================
# Social Media
# =========================================================

class SocialMediaListSerializer(
    serializers.ModelSerializer,
):

    class Meta:
        model = SocialMedia

        fields = (
            "id",
            "platform",
            "url",
            "icon",
            "order",
        )
