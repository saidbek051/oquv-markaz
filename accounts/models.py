from django.db import models
from django.contrib.auth.models import AbstractUser
from django.core.validators import MinValueValidator, MaxValueValidator
from django.core.exceptions import ValidationError


class User(AbstractUser):
    class Role(models.TextChoices):
        TEACHER = 'teacher', 'O\'qituvchi'
        STUDENT = 'student', 'O\'quvchi'

    role = models.CharField(
        max_length=10,
        choices=Role.choices,
        default=Role.STUDENT
    )
    phone_number = models.CharField(
        max_length=15,
        unique=True,
        help_text="Telefon raqami +998XXXXXXXXX formatida"
    )
    balance = models.DecimalField(
        max_digits=12,
        decimal_places=2,
        default=0,
        validators=[MinValueValidator(0)]
    )

    def clean(self):
        if not self.phone_number.startswith('+998') or len(self.phone_number) != 13:
            raise ValidationError("Iltimos, telefon raqamini to'g'ri formatda kiriting (+998XXXXXXXXX)")

    def __str__(self):
        return f"{self.get_full_name() or self.username} ({self.get_role_display()})"

