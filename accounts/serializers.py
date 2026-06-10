from rest_framework import serializers
from .models import *

class UserSerializer(serializers.ModelSerializer):
    class Meta:
        model = User
        fields = ['id', 'username', 'first_name', 'last_name', 'role', 'phone_number']
        extra_kwargs = {
            'password': {'write_only': True},
            'role': {'read_only': True}  # Faqat admin ro'yxatdan o'tkazishi mumkin
        }

