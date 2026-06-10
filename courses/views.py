from rest_framework import viewsets, permissions

from accounts.permissions import IsTeacher
from courses.models import Course, LessonSchedule
from courses.serializers import CourseSerializer, LessonScheduleSerializer


class CourseViewSet(viewsets.ModelViewSet):
    queryset = Course.objects.all()
    serializer_class = CourseSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        if self.request.user.role == 'teacher':
            return self.queryset.filter(teacher=self.request.user)
        elif self.request.user.role == 'student':
            return self.queryset.filter(enrollment__student=self.request.user, enrollment__is_active=True)
        return self.queryset.none()

    def perform_create(self, serializer):
        serializer.save(teacher=self.request.user)


class LessonScheduleViewSet(viewsets.ModelViewSet):
    queryset = LessonSchedule.objects.all()
    serializer_class = LessonScheduleSerializer
    permission_classes = [permissions.IsAuthenticated, IsTeacher]

    def get_queryset(self):
        return self.queryset.filter(course__teacher=self.request.user)
