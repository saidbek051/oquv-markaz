

from django.core.validators import MinValueValidator
from django.db import models
from django.utils import timezone
from rest_framework.exceptions import ValidationError

from enrollments.models import Enrollment


class TestResult(models.Model):
    enrollment = models.ForeignKey(
        Enrollment,
        on_delete=models.CASCADE,
        related_name='test_results'
    )
    test_name = models.CharField(max_length=100)
    score = models.DecimalField(
        max_digits=5,
        decimal_places=2,
        validators=[MinValueValidator(0)]
    )
    max_score = models.DecimalField(
        max_digits=5,
        decimal_places=2,
        validators=[MinValueValidator(0)]
    )
    date = models.DateField(default=timezone.now)
    notes = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-date', 'test_name']

    def clean(self):
        if self.score > self.max_score:
            raise ValidationError("Ball maksimal balldan ko'p bo'lishi mumkin emas")

    def percentage(self):
        return round((self.score / self.max_score) * 100, 2)

    def __str__(self):
        return f"{self.enrollment.student} - {self.test_name}: {self.score}/{self.max_score}"

