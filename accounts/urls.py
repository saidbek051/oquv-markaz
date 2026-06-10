from django.urls import path, include
from rest_framework.routers import DefaultRouter

from assessments.views import TestResultViewSet
from courses.views import CourseViewSet, LessonScheduleViewSet
from enrollments.views import EnrollmentViewSet, AttendanceViewSet
from payments.views import PaymentViewSet
from .views import *

router = DefaultRouter()
router.register(r'courses', CourseViewSet)
router.register(r'lessons', LessonScheduleViewSet)
router.register(r'enrollments', EnrollmentViewSet)
router.register(r'attendances', AttendanceViewSet)
router.register(r'tests', TestResultViewSet)
router.register(r'payments', PaymentViewSet)
router.register(r'dashboard', DashboardViewSet, basename='dashboard')

urlpatterns = [
    path('', include(router.urls)),
]