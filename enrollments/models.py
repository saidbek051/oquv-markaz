from django.db import models
from django.utils import timezone

from accounts.models import User
from courses.models import Course, LessonSchedule


class Enrollment(models.Model):
    student = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        limit_choices_to={'role': User.Role.STUDENT},
        related_name='enrollments'
    )
    course = models.ForeignKey(
        Course,
        on_delete=models.CASCADE,
        related_name='enrollments'
    )
    enrolled_at = models.DateTimeField(auto_now_add=True)
    is_active = models.BooleanField(default=True)

    class Meta:
        unique_together = ('student', 'course')
        ordering = ['-enrolled_at']

    def __str__(self):
        return f"{self.student} - {self.course}"

class Attendance(models.Model):
    class Status(models.TextChoices):
        PRESENT = 'present', 'Darsda bor'
        ABSENT = 'absent', 'Darsda yo\'q'
        ABSENT_WITH_REASON = 'absent_with_reason', 'Sababli qatnashmayapti'

    enrollment = models.ForeignKey(
        Enrollment,
        on_delete=models.CASCADE,
        related_name='attendances'
    )
    lesson = models.ForeignKey(
        LessonSchedule,
        on_delete=models.PROTECT,
        related_name='attendances'
    )
    date = models.DateField(default=timezone.now)
    status = models.CharField(
        max_length=20,
        choices=Status.choices,
        default=Status.PRESENT
    )
    marked_at = models.DateTimeField(auto_now_add=True)
    notes = models.TextField(blank=True)

    class Meta:
        unique_together = ('enrollment', 'lesson', 'date')
        ordering = ['-date', 'lesson__start_time']

    def __str__(self):
        return f"{self.enrollment.student} - {self.get_status_display()} - {self.date}"
