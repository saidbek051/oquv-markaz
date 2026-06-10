from rest_framework import viewsets, permissions
from rest_framework.decorators import action
from rest_framework.response import Response

from accounts.permissions import IsTeacher
from enrollments.models import Enrollment, Attendance
from enrollments.serializers import EnrollmentSerializer, AttendanceSerializer


class EnrollmentViewSet(viewsets.ModelViewSet):
    queryset = Enrollment.objects.all()
    serializer_class = EnrollmentSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        if self.request.user.role == 'teacher':
            return self.queryset.filter(course__teacher=self.request.user)
        elif self.request.user.role == 'student':
            return self.queryset.filter(student=self.request.user)
        return self.queryset.none()

    @action(detail=True, methods=['post'], permission_classes=[IsTeacher])
    def approve(self, request, pk=None):
        enrollment = self.get_object()
        enrollment.is_active = True
        enrollment.save()
        # Bildirishnoma yuborish
        self.send_notification(enrollment.student, "Sizning ro'yxatdan o'tish tasdiqlandi")
        return Response({'status': 'approved'})


class AttendanceViewSet(viewsets.ModelViewSet):
    queryset = Attendance.objects.all()
    serializer_class = AttendanceSerializer
    permission_classes = [permissions.IsAuthenticated, IsTeacher]

    def get_queryset(self):
        return self.queryset.filter(lesson__course__teacher=self.request.user)

    def perform_create(self, serializer):
        serializer.save(marked_by=self.request.user)

        # Agar 5 va undan ko'p dars qoldirgan bo'lsa, bildirishnoma yuborish
        enrollment = serializer.validated_data['enrollment']
        absent_count = Attendance.objects.filter(
            enrollment=enrollment,
            status__in=['absent', 'absent_with_reason'],
            date__month=timezone.now().month
        ).count()

        if absent_count >= 5:
            self.send_notification(
                enrollment.student,
                f"Siz {absent_count} marta dars qoldirdingiz. E'tibor bering!"
            )
            self.send_notification(
                enrollment.course.teacher,
                f"{enrollment.student.username} {absent_count} marta dars qoldirdi"
            )
