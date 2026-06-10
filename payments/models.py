from django.core.validators import MinValueValidator, MaxValueValidator
from django.db import models
from django.utils import timezone
from rest_framework.exceptions import ValidationError

from accounts.models import User
from courses.models import Course


class Payment(models.Model):
    student = models.ForeignKey(
        User,
        on_delete=models.PROTECT,
        limit_choices_to={'role': User.Role.STUDENT},
        related_name='payments'
    )
    course = models.ForeignKey(
        Course,
        on_delete=models.PROTECT,
        related_name='payments'
    )
    amount = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        validators=[MinValueValidator(0)]
    )
    month = models.PositiveSmallIntegerField(
        validators=[MinValueValidator(1), MaxValueValidator(12)]
    )
    year = models.PositiveSmallIntegerField()
    is_installment = models.BooleanField(default=False)
    installment_parts = models.PositiveSmallIntegerField(default=1)
    paid_parts = models.PositiveSmallIntegerField(default=0)
    created_at = models.DateTimeField(auto_now_add=True)
    payment_date = models.DateField(default=timezone.now)
    is_confirmed = models.BooleanField(default=False)

    class Meta:
        ordering = ['-payment_date']
        unique_together = ('student', 'course', 'month', 'year')

    def clean(self):
        if self.paid_parts > self.installment_parts:
            raise ValidationError("To'langan qismlar bo'limlar sonidan ko'p bo'lishi mumkin emas")

    def remaining_amount(self):
        return self.amount - (self.amount * self.paid_parts / self.installment_parts)

    def __str__(self):
        return f"{self.student} - {self.course} - {self.amount} so'm ({self.month}/{self.year})"