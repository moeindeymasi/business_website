from rest_framework import serializers
from .models import ContactMessage, Ticket, TicketReply


class ContactMessageCreateSerializer(serializers.ModelSerializer):

    class Meta:
        model = ContactMessage
        fields = [
            'subject',
            'content',
        ]

    # def create(self, validated_data):

    #     request = self.context['request']

    #     validated_data['user'] = (
    #         request.user
    #     )

    #     return super().create(validated_data)


class ContactMessageListSerializer(serializers.ModelSerializer):

    class Meta:
        model = ContactMessage
        fields = [
            'id',
            'subject',
            'content',
            'created_date',
        ]


class TicketCreateSerializer(serializers.ModelSerializer):

    class Meta:
        model = Ticket
        fields = [
            'subject',
            'content',
            'attachment',
        ]

    # def create(self, validated_data):

    #     request = self.context['request']

    #     validated_data['user'] = (
    #         request.user
    #     )

    #     return super().create(validated_data)


class TicketListSerializer(serializers.ModelSerializer):
    url = serializers.SerializerMethodField()

    class Meta:
        model = Ticket
        fields = [
            'id',
            'subject',
            'status',
            'created_date',
            'url',
        ]

    def get_url(self, obj):
        request = self.context.get('request')
        return request.build_absolute_uri(obj.get_absolute_url())


class TicketReplySerializer(serializers.ModelSerializer):

    # sender = serializers.StringRelatedField()

    class Meta:
        model = TicketReply
        fields = [
            'id',
            # 'sender',
            'content',
            'attachment',
            'created_date',
        ]


class TicketDetailSerializer(serializers.ModelSerializer):

    replies = TicketReplySerializer(
        many=True,
        read_only=True
    )

    class Meta:
        model = Ticket
        fields = [
            'id',
            'subject',
            'content',
            'attachment',
            'status',
            'created_date',
            'replies',
        ]


class TicketReplyCreateSerializer(serializers.ModelSerializer):

    class Meta:
        model = TicketReply
        fields = [
            'content',
            'attachment',
        ]
