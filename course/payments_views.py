from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
from rest_framework.permissions import IsAuthenticated
from drf_spectacular.utils import extend_schema, OpenApiResponse

from .models import Course
from .serializers import CourseSerializer
from . import stripe_service


class CreatePaymentView(APIView):
    permission_classes = [IsAuthenticated]
    serializer_class = CourseSerializer  # ← добавлено

    @extend_schema(
        summary="Создать платёжную сессию для курса",
        responses={200: OpenApiResponse(description="Ссылка на оплату")},
    )
    def post(self, request, course_id):
        try:
            course = Course.objects.get(id=course_id)
        except Course.DoesNotExist:
            return Response({"detail": "Курс не найден."}, status=status.HTTP_404_NOT_FOUND)

        product = stripe_service.create_product(name=course.title, description=course.description or "")
        price = stripe_service.create_price(product_id=product["id"], amount=1000, currency="usd")
        success_url = request.build_absolute_uri("/api/payments/success/")
        cancel_url = request.build_absolute_uri("/api/payments/cancel/")
        session = stripe_service.create_checkout_session(price["id"], success_url, cancel_url)

        return Response({"session_id": session["id"], "url": session["url"]})


class PaymentSuccessView(APIView):
    permission_classes = [IsAuthenticated]
    serializer_class = CourseSerializer  # ← добавлено

    @extend_schema(summary="Страница успешной оплаты")
    def get(self, request):
        return Response({"detail": "Оплата прошла успешно"})


class PaymentCancelView(APIView):
    permission_classes = [IsAuthenticated]
    serializer_class = CourseSerializer  # ← добавлено

    @extend_schema(summary="Страница отмены оплаты")
    def get(self, request):
        return Response({"detail": "Оплата отменена"})