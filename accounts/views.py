from rest_framework.generics import RetrieveUpdateAPIView
from rest_framework.permissions import IsAuthenticated
from .models import Profile
from . import serializers


class ProfileRetrieveUpdateAPIView(RetrieveUpdateAPIView):

    permission_classes = [
        IsAuthenticated,
    ]

    def get_object(self):
        return self.request.user.profile

    def get_serializer_class(self):
        if self.request.method == "GET":
            return serializers.ProfileDetailSerializer

        return serializers.ProfileUpdateSerializer
