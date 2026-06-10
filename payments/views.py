from rest_framework import viewsets, permissions

from payments.models import Payment
from payments.serializers import PaymentSerializer


class PaymentViewSet(viewsets.ModelViewSet):
    queryset = Payment.objects.all()
    serializer_class = PaymentSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        if self.request.user.role == 'teacher':
            return self.queryset.filter(course__teacher=self.request.user)
        elif self.request.user.role == 'student':
            return self.queryset.filter(student=self.request.user)
        return self.queryset.none()

    def perform_create(self, serializer):
        payment = serializer.save()
        payment.student.balance += payment.amount
        payment.student.save()

        if payment.is_installment and payment.paid_parts < payment.installment_parts:
            self.send_notification(
                payment.student,
                f"Siz {payment.month}/{payment.year} oyi uchun to'lovni to'liq amalga oshirmadingiz"
            )
            self.send_notification(
                payment.course.teacher,
                f"{payment.student.username} {payment.month}/{payment.year} oyi uchun to'lovni to'liq amalga oshirmadi"
            )
