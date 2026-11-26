from django.contrib.auth.password_validation import validate_password
from rest_framework import serializers
from .models import User

class UserSerializer(serializers.ModelSerializer):
    class Meta:
        model = User
        fields = ['id', 'username','email','phone']


class RegisterSerializer(serializers.ModelSerializer):
    password = serializers.CharField(write_only = True)

    class Meta:
        model = User
        fields = ['username', 'email','phone','password'] 

    def validate(self, attrs):
        temp_user = User(username = attrs.get('username'),email = attrs.get('email',))
        validate_password(attrs['password'], temp_user)

        return attrs

    def create(self, validated_data):
        return User.objects.create_user(**validated_data)