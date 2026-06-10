from django.db.models.signals import post_save
from django.dispatch import receiver
from django.utils import timezone
from enrollments.models import Attendance
from payments.models import Payment


@receiver(post_save, sender=Attendance)
def check_absent_students(sender, instance, created, **kwargs):
    if created and instance.status != 'present':
        absent_count = Attendance.objects.filter(
            enrollment=instance.enrollment,
            status__in=['absent', 'absent_with_reason'],
            date__month=timezone.now().month
        ).count()

        if absent_count >= 5:
            send_notification(
                instance.enrollment.student.phone_number,
                f"Siz {absent_count} marta dars qoldirdingiz. E'tibor bering!"
            )
            send_notification(
                instance.enrollment.course.teacher.phone_number,
                f"{instance.enrollment.student.username} {absent_count} marta dars qoldirdi"
            )


@receiver(post_save, sender=Payment)
def check_payment_status(sender, instance, created, **kwargs):
    if instance.is_installment and instance.paid_parts < instance.installment_parts:
        today = timezone.now().date()
        if today.day >= 25:
            send_notification(
                instance.student.phone_number,
                f"Siz {instance.month}/{instance.year} oyi uchun to'lovni to'liq amalga oshirmadingiz"
            )
            send_notification(
                instance.course.teacher.phone_number,
                f"{instance.student.username} {instance.month}/{instance.year} oyi uchun to'lovni to'liq amalga oshirmadi"
            )


def send_notification(phone_number, message):
    print(f"Notification to {phone_number}: {message}")