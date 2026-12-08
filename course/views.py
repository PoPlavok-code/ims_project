from rest_framework import viewsets
from rest_framework import generics
from .models import Course, Lesson
from .serializers import CourseSerializer, LessonSerializer


# ===== КУРСЫ: через ViewSet (всё в одном) =====
class CourseViewSet(viewsets.ModelViewSet):
    queryset = Course.objects.all()
    serializer_class = CourseSerializer


# ===== УРОКИ: через Generic-классы (по операциям) =====

# GET /lessons/  — список уроков
# POST /lessons/ — создать урок
class LessonListCreateAPIView(generics.ListCreateAPIView):
    queryset = Lesson.objects.all()
    serializer_class = LessonSerializer


# GET /lessons/<id>/  — один урок
# PUT /lessons/<id>/  — изменить урок
# DELETE /lessons/<id>/ — удалить урок
class LessonRetrieveUpdateDestroyAPIView(generics.RetrieveUpdateDestroyAPIView):
    queryset = Lesson.objects.all()
    serializer_class = LessonSerializer