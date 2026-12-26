from django.urls import path, include
from rest_framework.routers import DefaultRouter
from . import payments_views  # ← новый импорт
from .views import (
    CourseViewSet,
    LessonListCreateAPIView,
    LessonRetrieveUpdateDestroyAPIView,
    CourseSubscriptionView,
)


router = DefaultRouter()
router.register(prefix='courses', viewset=CourseViewSet, basename='course')

urlpatterns = [
    path('', include(router.urls)),
    path('lessons/', LessonListCreateAPIView.as_view(), name='lesson-list'),
    path('lessons/<int:pk>/', LessonRetrieveUpdateDestroyAPIView.as_view(), name='lesson-detail'),
    path('courses/<int:course_id>/subscribe/', CourseSubscriptionView.as_view(), name='course-subscribe'),

    # ← ПЛАТЕЖИ (это то, чего не хватало)
    path('payments/create/<int:course_id>/', payments_views.CreatePaymentView.as_view(), name='create-payment'),
    path('payments/success/', payments_views.PaymentSuccessView.as_view(), name='payment-success'),
    path('payments/cancel/', payments_views.PaymentCancelView.as_view(), name='payment-cancel'),
]