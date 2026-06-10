from rest_framework import viewsets, permissions

from accounts.permissions import IsTeacher
from assessments.models import TestResult
from assessments.serializers import TestResultSerializer


class TestResultViewSet(viewsets.ModelViewSet):
    queryset = TestResult.objects.all()
    serializer_class = TestResultSerializer
    permission_classes = [permissions.IsAuthenticated, IsTeacher]

    def get_queryset(self):
        return self.queryset.filter(enrollment__course__teacher=self.request.user)

    def perform_create(self, serializer):
        serializer.save(created_by=self.request.user)
