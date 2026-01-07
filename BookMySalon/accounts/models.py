from django.contrib.auth.models import AbstractUser
from django.db import models


class User(AbstractUser):
    ROLE_CHOICES = (
        ('ADMIN', 'Admin'),
        ('SHOP_OWNER', 'Shop Owner'),
        ('CUSTOMER', 'Customer'),
    )

    role = models.CharField(
        max_length=20,
        choices=ROLE_CHOICES,
        default='CUSTOMER'
    )

    def __str__(self):
        return f"{self.username} ({self.role})"


class Salon(models.Model):
    owner = models.OneToOneField(
        User,
        on_delete=models.CASCADE,
        related_name='salon'
    )

    # ─── Basic Info ───
    name = models.CharField(max_length=100)
    phone = models.CharField(max_length=15)
    email = models.EmailField(null=True, blank=True)

    # ─── Address ───
    shop_no = models.CharField(max_length=50, null=True, blank=True)
    street = models.CharField(max_length=100, null=True, blank=True)
    landmark = models.CharField(max_length=100, null=True, blank=True)
    city = models.CharField(max_length=50, null=True, blank=True)
    district = models.CharField(max_length=50, null=True, blank=True)
    state = models.CharField(max_length=50, null=True, blank=True)
    pincode = models.CharField(max_length=6, null=True, blank=True)

    # ─── Legal ───
    shop_license_number = models.CharField(
        max_length=50,
        null=True,
        blank=True
    )

    shop_license_document = models.FileField(
        upload_to='salon_licenses/',
        null=True,
        blank=True
    )

    gst_number = models.CharField(max_length=20, null=True, blank=True)
    pan_number = models.CharField(max_length=20, null=True, blank=True)

    # ─── Online ───
    map_link = models.URLField(null=True, blank=True)
    website = models.URLField(null=True, blank=True)

    # ─── Admin Control ───
    is_verified = models.BooleanField(default=False)

    def __str__(self):
        return self.name



