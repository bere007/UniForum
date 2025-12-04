from rest_framework import serializers
from django.contrib.auth import get_user_model, authenticate

User = get_user_model()


# 🔹 Регистрация
class RegisterSerializer(serializers.ModelSerializer):
    password = serializers.CharField(write_only=True, min_length=5)

    class Meta:
        model = User
        fields = ['username', 'email', 'password']

    def create(self, validated_data):
        user = User.objects.create_user(
            username=validated_data['username'],
            email=validated_data['email'],
            password=validated_data['password']
        )
        return user


# 🔹 Профиль пользователя (для вывода)
class UserSerializer(serializers.ModelSerializer):
    class Meta:
        model = User
        fields = ['id', 'username', 'email', 'bio', 'is_moderator']


# 🔹 Логин
class LoginSerializer(serializers.Serializer):
    username = serializers.CharField(required=True)
    password = serializers.CharField(write_only=True, required=True)

    def validate(self, data):
        username = data.get('username')
        password = data.get('password')

        if username is None or password is None:
            raise serializers.ValidationError("Username and password are required")

        user = authenticate(username=username, password=password)
        if not user:
            raise serializers.ValidationError("Invalid credentials or inactive account")

        if not user.is_active:
            raise serializers.ValidationError("User account is disabled")

        return user


class UpdateProfileSerializer(serializers.ModelSerializer):
    password = serializers.CharField(write_only=True, required=False)

    class Meta:
        model = User
        fields = ['email', 'bio', 'password']

    def update(self, instance, validated_data):
        password = validated_data.pop('password', None)

        # обновляем остальные поля
        for attr, value in validated_data.items():
            setattr(instance, attr, value)

        # если пароль передан — обновляем его правильно
        if password:
            instance.set_password(password)

        instance.save()
        return instance


