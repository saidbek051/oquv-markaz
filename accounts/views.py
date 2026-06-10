from rest_framework import viewsets, permissions
from rest_framework.response import Response
from rest_framework.decorators import action
from django.db.models import Count, Sum

from assessments.models import TestResult
from assessments.serializers import TestResultSerializer
from courses.models import Course
from enrollments.models import Enrollment, Attendance
from payments.models import Payment
from payments.serializers import PaymentSerializer
from .serializers import *



class DashboardViewSet(viewsets.ViewSet):
    permission_classes = [permissions.IsAuthenticated]

    @action(detail=False, methods=['get'])
    def student_stats(self, request):
        if request.user.role != 'student':
            return Response({'error': 'Only for students'}, status=403)

        # O'quvchining umumiy statistikasi
        enrollments = Enrollment.objects.filter(student=request.user, is_active=True)
        current_month = timezone.now().month

        # Davomat statistikasi
        attendance_stats = Attendance.objects.filter(
            enrollment__in=enrollments,
            date__month=current_month
        ).values('status').annotate(count=Count('id'))

        # Test natijalari
        test_results = TestResult.objects.filter(enrollment__in=enrollments).order_by('-date')

        # To'lovlar
        payments = Payment.objects.filter(student=request.user).order_by('-year', '-month')

        return Response({
            'attendance': attendance_stats,
            'test_results': TestResultSerializer(test_results, many=True).data,
            'payments': PaymentSerializer(payments, many=True).data
        })

    @action(detail=False, methods=['get'])
    def teacher_stats(self, request):
        if request.user.role != 'teacher':
            return Response({'error': 'Only for teachers'}, status=403)

        # O'qituvchining kurslari bo'yicha statistikalar
        courses = Course.objects.filter(teacher=request.user)
        current_month = timezone.now().month

        course_stats = []
        for course in courses:
            enrollments = Enrollment.objects.filter(course=course, is_active=True)

            # Har bir kurs uchun davomat statistikasi
            attendance = Attendance.objects.filter(
                enrollment__in=enrollments,
                date__month=current_month
            ).values('status').annotate(count=Count('id'))

            # Test natijalari
            test_results = TestResult.objects.filter(enrollment__in=enrollments).order_by('-date')

            # To'lovlar
            payments = Payment.objects.filter(course=course).aggregate(total=Sum('amount'))

            course_stats.append({
                'course': CourseSerializer(course).data,
                'attendance': attendance,
                'test_results': TestResultSerializer(test_results, many=True).data[:5],
                'total_payments': payments['total'] or 0
            })

        return Response({'courses': course_stats})
