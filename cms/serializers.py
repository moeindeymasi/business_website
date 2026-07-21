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
        )


class StaticPageListSerializer(serializers.ModelSerializer):

    class Meta:
        model = StaticPage
        fields = (
            "title",
            "slug",
        )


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
