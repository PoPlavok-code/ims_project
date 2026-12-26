from rest_framework import viewsets, generics
from rest_framework.permissions import IsAuthenticated
from .models import Course, Lesson, CourseSubscription
from .serializers import CourseSerializer, LessonSerializer
from .permissions import IsOwnerOrModerator
from .paginators import CustomPagination
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
from drf_spectacular.utils import extend_schema, OpenApiResponse


class CourseViewSet(viewsets.ModelViewSet):
    queryset = Course.objects.all()
    serializer_class = CourseSerializer
    permission_classes = [IsAuthenticated, IsOwnerOrModerator]
    pagination_class = CustomPagination

    def get_serializer_context(self):
        context = super().get_serializer_context()
        context['request'] = self.request
        return context

    def get_queryset(self):
        qs = super().get_queryset()
        if self.request.user.groups.filter(name='moderators').exists():
            return qs
        return qs.filter(owner=self.request.user)

    def perform_create(self, serializer):
        serializer.save(owner=self.request.user)


class LessonListCreateAPIView(generics.ListCreateAPIView):
    serializer_class = LessonSerializer
    permission_classes = [IsAuthenticated, IsOwnerOrModerator]
    pagination_class = CustomPagination

    def get_queryset(self):
        qs = Lesson.objects.all()
        if self.request.user.groups.filter(name='moderators').exists():
            return qs
        return qs.filter(owner=self.request.user)

    def perform_create(self, serializer):
        serializer.save(owner=self.request.user)


class LessonRetrieveUpdateDestroyAPIView(generics.RetrieveUpdateDestroyAPIView):
    serializer_class = LessonSerializer
    permission_classes = [IsAuthenticated, IsOwnerOrModerator]

    def get_queryset(self):
        qs = Lesson.objects.all()
        if self.request.user.groups.filter(name='moderators').exists():
            return qs
        return qs.filter(owner=self.request.user)


class CourseSubscriptionView(APIView):
    permission_classes = [IsAuthenticated]
    serializer_class = CourseSerializer

    @extend_schema(
        summary="Оформить подписку на курс",
        responses={201: OpenApiResponse(description="Подписка оформлена")},
    )
    def post(self, request, course_id):
        course = Course.objects.get(id=course_id)
        _, created = CourseSubscription.objects.get_or_create(
            user=request.user,
            course=course
        )
        if created:
            return Response({"detail": "Подписка оформлена."}, status=status.HTTP_201_CREATED)
        return Response({"detail": "Вы уже подписаны."}, status=status.HTTP_400_BAD_REQUEST)

    @extend_schema(
        summary="Отписаться от курса",
        responses={204: OpenApiResponse(description="Подписка удалена")},
    )
    def delete(self, request, course_id):
        course = Course.objects.get(id=course_id)
        deleted, _ = CourseSubscription.objects.filter(
            user=request.user,
            course=course
        ).delete()
        if deleted:
            return Response(status=status.HTTP_204_NO_CONTENT)
        return Response({"detail": "Подписка не найдена."}, status=status.HTTP_404_NOT_FOUND)