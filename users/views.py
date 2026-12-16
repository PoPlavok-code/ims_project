from rest_framework import viewsets, permissions
from rest_framework.filters import OrderingFilter
from rest_framework.decorators import action
from rest_framework.response import Response
from django.contrib.auth import get_user_model
from django_filters.rest_framework import DjangoFilterBackend
from .serializers import (
    UserSerializer, PublicUserSerializer, PrivateUserSerializer,
    PaymentSerializer,
)
from .models import Payment

User = get_user_model()


class UserViewSet(viewsets.ModelViewSet):
    """
    CRUD для пользователей.
    create — регистрация (публично).
    retrieve/update/delete — только аутентифицированные.
    """
    queryset = User.objects.all()
    serializer_class = UserSerializer
    permission_classes = [permissions.AllowAny]

    def get_permissions(self):
        if self.action == 'create':
            return [permissions.AllowAny()]
        return [permissions.IsAuthenticated()]

    def get_serializer_class(self):
        if self.action == 'retrieve':
            if self.get_object() == self.request.user:
                return PrivateUserSerializer
            return PublicUserSerializer
        return UserSerializer

    def get_object(self):
        obj = super().get_object()
        if self.action in ['update', 'partial_update', 'destroy']:
            if obj != self.request.user:
                from rest_framework.exceptions import PermissionDenied
                raise PermissionDenied('Вы можете редактировать только свой профиль.')
        return obj

    @action(detail=False, methods=['get'], permission_classes=[permissions.IsAuthenticated])
    def me(self, request):
        """Получить свой профиль."""
        serializer = self.get_serializer(request.user)
        return Response(serializer.data)


class PaymentViewSet(viewsets.ModelViewSet):
    queryset = Payment.objects.all()
    serializer_class = PaymentSerializer
    filter_backends = [DjangoFilterBackend, OrderingFilter]
    filterset_fields = ['paid_course', 'paid_lesson', 'payment_method']
    ordering_fields = ['payment_date']
    ordering = ['-payment_date']