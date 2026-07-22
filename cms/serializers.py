from rest_framework import serializers
from .models import SiteSetting, HeroSlider, StaticPage, FAQ, SocialMedia


class SiteSettingDetailSerializer(serializers.ModelSerializer):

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


class HeroSliderSerializer(serializers.ModelSerializer):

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


class StaticPageListSerializer(serializers.ModelSerializer):
    url = serializers.SerializerMethodField()

    class Meta:
        model = StaticPage
        fields = (
            "title",
            "slug",
            "url",
        )

    def get_url(self, obj):
        request = self.context.get('request')
        return request.build_absolute_uri(obj.get_absolute_url())


class StaticPageDetailSerializer(serializers.ModelSerializer):

    class Meta:
        model = StaticPage
        fields = (
            "title",
            "slug",
            "content",
        )


class FAQSerializer(serializers.ModelSerializer):

    class Meta:
        model = FAQ
        fields = (
            "id",
            "question",
            "answer",
            "order",
        )


class SocialMediaSerializer(serializers.ModelSerializer):

    class Meta:
        model = SocialMedia
        fields = (
            "id",
            "platform",
            "url",
            "icon",
            "order",
        )
