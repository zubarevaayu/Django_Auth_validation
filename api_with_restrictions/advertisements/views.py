from django.shortcuts import render
from django_filters.rest_framework import DjangoFilterBackend
from rest_framework import status
from rest_framework.permissions import IsAuthenticated, IsAuthenticatedOrReadOnly
from rest_framework.response import Response
from rest_framework.throttling import AnonRateThrottle
from rest_framework.viewsets import ModelViewSet

from advertisements.models import Advertisement
from advertisements.permissions import IsOwnerOrReadOnly
from advertisements.serializers import AdvertisementSerializer



class AdvertisementViewSet(ModelViewSet):
    """ViewSet для объявлений."""
    queryset = Advertisement.objects.all()
    serializer_class = AdvertisementSerializer
    filter_backends = [DjangoFilterBackend]
    filterset_fields = ['creator', 'created_at', 'status']
    permission_classes = [IsAuthenticated, IsOwnerOrReadOnly]
    throttle_classes = [AnonRateThrottle]


    def get_permissions(self):
        """Получение прав для действий."""
        if self.action == "create":
            # Создавать могут только аутентифицированные владельцы
            return [IsAuthenticated()]

        elif self.action in ["update", "destroy", "partial_update"]:
            return [IsAuthenticated(), IsOwnerOrReadOnly()]
        return [IsAuthenticatedOrReadOnly()]

    def perform_create(self, serializer):
        """Автоматическое сохранение текущего пользователя как создателя"""
        serializer.save(creator=self.request.user)

    def check_ownership(self, instance, request):
        """Вспомогательный метод для проверки прав"""
        if instance.creator != request.user:
            return Response(
                {"detail": "У вас нет прав для выполнения этого действия."},
                status=status.HTTP_403_FORBIDDEN
            )
        return None

    def update(self, request, *args, **kwargs):
        """Обновление с проверкой прав"""
        instance = self.get_object()
        response = self.check_ownership(instance, request)
        if response:
            return response
        return super().update(request, *args, **kwargs)


    def destroy(self, request, *args, **kwargs):
        """Удаление объявления с проверкой прав"""
        instance = self.get_object()
        response = self.check_ownership(instance, request)
        if response:
            return response

        self.perform_destroy(instance)
        return Response(
            {"detail": "Объявление успешно удалено."},
            status=status.HTTP_200_OK
        )
