from rest_framework import serializers

from advertisements.models import CustomUser, Advertisement, AdvertisementStatusChoices
from rest_framework.exceptions import ValidationError


class UserSerializer(serializers.ModelSerializer):
    """Serializer для пользователя."""

    class Meta:
        model = CustomUser
        fields = ('id', 'username', 'first_name', 'last_name')

class AdvertisementSerializer(serializers.ModelSerializer):
    """Serializer для объявления."""
    creator = UserSerializer(read_only=True)

    class Meta:
        model = Advertisement
        fields = ['id', 'title', 'description', 'creator', 'status', 'created_at', 'updated_at']
        read_only_fields = ['creator', 'created_at', 'updated_at']

    def create(self, validated_data):
        """Метод для создания"""
        # Простановка значения поля создатель по-умолчанию.
        # Текущий пользователь является создателем объявления
        # изменить или переопределить его через API нельзя.
        # обратите внимание на `context` – он выставляется автоматически
        # через методы ViewSet.
        # само поле при этом объявляется как `read_only=True`
        validated_data["creator"] = self.context["request"].user
        return super().create(validated_data)

    def validate(self, data):
        """Метод для валидации. Вызывается при создании и обновлении."""
        user = self.context["request"].user

        # Проверяем, что пользователь аутентифицирован
        if not user.is_authenticated:
            raise ValidationError("Пользователь должен быть аутентифицирован")

        # Проверяем статус
        status = data.get('status')
        if status is None:
            if self.instance:
                status = self.instance.status
            else:
                status = AdvertisementStatusChoices.OPEN

        if status == AdvertisementStatusChoices.OPEN:
            # Получаем количество открытых объявлений пользователя
            open_ads_count = Advertisement.objects.filter(
                creator=user,
                status=AdvertisementStatusChoices.OPEN
            ).count()

            # Если это обновление существующего объявления и оно было OPEN, исключаем его из подсчета
            if self.instance and self.instance.status == AdvertisementStatusChoices.OPEN:
                open_ads_count -= 1

            # Проверяем лимит
            if open_ads_count >= 10:
                raise ValidationError({
                    "status": "Нельзя иметь больше 10 открытых объявлений."
                              "Закройте некоторые объявления перед созданием новых."
                })

        return data
