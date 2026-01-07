from django.db import models
from django.conf import settings
from accounts.models import Salon
from django.utils import timezone
from django.core.validators import MinValueValidator, MaxValueValidator

User = settings.AUTH_USER_MODEL


# ==================================================
# SERVICE MODEL
# ==================================================
class Service(models.Model):
    CATEGORY_CHOICES = (
        ('Hair', 'Hair'),
        ('Beard', 'Beard'),
        ('Facial', 'Facial'),
        ('Skin', 'Skin'),
        ('Massage', 'Massage'),
        ('Bridal', 'Bridal'),
        ('Packages', 'Packages'),
    )

    GENDER_CHOICES = (
        ('Male', 'Male'),
        ('Female', 'Female'),
        ('Unisex', 'Unisex'),
    )

    salon = models.ForeignKey(
        Salon,
        on_delete=models.CASCADE,
        related_name='core_services'
    )
    category = models.CharField(max_length=50, choices=CATEGORY_CHOICES)
    name = models.CharField(max_length=100)
    price = models.DecimalField(max_digits=8, decimal_places=2)
    duration = models.PositiveIntegerField(help_text="Duration in minutes")
    gender = models.CharField(max_length=10, choices=GENDER_CHOICES, default='Unisex')
    description = models.TextField(blank=True)
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        unique_together = ('salon', 'category', 'name')
        ordering = ['category', 'name']

    def __str__(self):
        return f"{self.name} - {self.salon.name}"


# ==================================================
# CART MODELS
# ==================================================
class Cart(models.Model):
    user = models.OneToOneField(
        User,
        on_delete=models.CASCADE,
        related_name='cart'
    )
    created_at = models.DateTimeField(auto_now_add=True)

    def total_price(self):
        return sum(item.service.price * item.quantity for item in self.items.all())

    def total_duration(self):
        return sum(item.service.duration * item.quantity for item in self.items.all())

    def __str__(self):
        return f"Cart - {self.user}"


class CartItem(models.Model):
    cart = models.ForeignKey(
        Cart,
        related_name='items',
        on_delete=models.CASCADE
    )
    service = models.ForeignKey(Service, on_delete=models.CASCADE)
    quantity = models.PositiveIntegerField(default=1)

    def __str__(self):
        return f"{self.service.name} x {self.quantity}"


# ==================================================
# APPOINTMENT MODEL - SIMPLIFIED VERSION
# ==================================================
class Appointment(models.Model):
    STATUS_CHOICES = [
        ('WAITING', 'Waiting'),
        ('SERVING', 'Serving'),
        ('COMPLETED', 'Completed'),
        ('CANCELLED', 'Cancelled'),
    ]

    customer = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='customer_appointments'
    )
    salon = models.ForeignKey(
        Salon,
        on_delete=models.CASCADE,
        related_name="appointments"
    )
    token_number = models.PositiveIntegerField()
    date = models.DateField()  # Changed from auto_now_add=True
    status = models.CharField(
        max_length=20,
        choices=STATUS_CHOICES,
        default='WAITING'
    )
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        unique_together = ('salon', 'date', 'token_number')
        ordering = ['date', 'token_number']

    def __str__(self):
        return f"{self.salon.name} | Date: {self.date} | Token: {self.token_number}"
    
    # NO save() method for now
    # NO position_in_queue or estimated_wait_time fields for now
    
    def get_queue_info(self):
        """Calculate queue info dynamically (no database fields needed)"""
        waiting_ahead = Appointment.objects.filter(
            salon=self.salon,
            date=self.date,
            status='WAITING',
            token_number__lt=self.token_number
        ).count()
        
        currently_serving = Appointment.objects.filter(
            salon=self.salon,
            date=self.date,
            status='SERVING'
        ).first()
        
        completed_today = Appointment.objects.filter(
            salon=self.salon,
            date=self.date,
            status='COMPLETED'
        ).count()
        
        total_today = Appointment.objects.filter(
            salon=self.salon,
            date=self.date
        ).count()
        
        # Simple wait time estimation
        avg_service_time = 30  # minutes
        estimated_wait = waiting_ahead * avg_service_time
        
        return {
            'waiting_ahead': waiting_ahead,
            'position': waiting_ahead + 1,
            'currently_serving_token': currently_serving.token_number if currently_serving else None,
            'total_appointments_today': total_today,
            'completed_today': completed_today,
            'estimated_wait_time': estimated_wait
        }


# ==================================================
# APPOINTMENT ↔ SERVICE (LINK TABLE)
# ==================================================
class AppointmentService(models.Model):
    appointment = models.ForeignKey(
        Appointment,
        related_name="appointment_services",
        on_delete=models.CASCADE
    )
    service = models.ForeignKey(Service, on_delete=models.CASCADE)
    quantity = models.PositiveIntegerField(default=1)
    
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        unique_together = ('appointment', 'service')
    
    def __str__(self):
        return f"{self.service.name} x{self.quantity}"

# ==================================================
# QUEUE MANAGEMENT MODEL (Optional but helpful)
# ==================================================
class DailyQueue(models.Model):
    """Tracks daily queue statistics for each salon"""
    salon = models.ForeignKey(
        Salon,
        on_delete=models.CASCADE,
        related_name='daily_queues'
    )
    date = models.DateField()
    
    # Queue statistics
    total_tokens = models.PositiveIntegerField(default=0)
    served_tokens = models.PositiveIntegerField(default=0)
    waiting_tokens = models.PositiveIntegerField(default=0)
    cancelled_tokens = models.PositiveIntegerField(default=0)
    no_show_tokens = models.PositiveIntegerField(default=0)
    
    # Performance metrics
    average_wait_time = models.PositiveIntegerField(default=0, help_text="In minutes")
    average_service_time = models.PositiveIntegerField(default=0, help_text="In minutes")
    
    # Queue start and end times
    queue_start_time = models.TimeField(null=True, blank=True)
    queue_end_time = models.TimeField(null=True, blank=True)
    
    # Current serving token
    current_token = models.PositiveIntegerField(default=0)
    
    # Is queue active for the day?
    is_active = models.BooleanField(default=True)
    
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        unique_together = ('salon', 'date')
        ordering = ['-date']
        verbose_name = "Daily Queue"
        verbose_name_plural = "Daily Queues"
    
    def __str__(self):
        return f"{self.salon.name} - {self.date} - Tokens: {self.total_tokens}"
    
    def update_statistics(self):
        """Update all queue statistics from appointments"""
        appointments = Appointment.objects.filter(
            salon=self.salon,
            date=self.date
        )
        
        self.total_tokens = appointments.count()
        self.served_tokens = appointments.filter(status='COMPLETED').count()
        self.waiting_tokens = appointments.filter(status='WAITING').count()
        self.cancelled_tokens = appointments.filter(status='CANCELLED').count()
        self.no_show_tokens = appointments.filter(status='NO_SHOW').count()
        
        # Get currently serving appointment
        serving = appointments.filter(status='SERVING').first()
        self.current_token = serving.token_number if serving else 0
        
        # Calculate average wait time (simplified)
        completed = appointments.filter(status='COMPLETED')
        if completed.exists():
            total_wait = 0
            for appt in completed:
                if appt.service_start_time and appt.created_at:
                    wait_minutes = (appt.service_start_time - appt.created_at).total_seconds() / 60
                    total_wait += wait_minutes
            self.average_wait_time = int(total_wait / completed.count()) if completed.count() > 0 else 0
        
        self.save()


# ==================================================
# NOTIFICATION MODEL (For queue updates)
# ==================================================
class QueueNotification(models.Model):
    NOTIFICATION_TYPES = [
        ('TOKEN_CALL', 'Your Token is Called'),
        ('QUEUE_UPDATE', 'Queue Position Update'),
        ('DELAY', 'Service Delay'),
        ('CANCELLATION', 'Appointment Cancelled'),
        ('REMINDER', 'Appointment Reminder'),
    ]
    
    user = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name='queue_notifications'
    )
    appointment = models.ForeignKey(
        Appointment,
        on_delete=models.CASCADE,
        related_name='notifications'
    )
    notification_type = models.CharField(max_length=20, choices=NOTIFICATION_TYPES)
    message = models.TextField()
    is_read = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        ordering = ['-created_at']
    
    def __str__(self):
        return f"{self.notification_type} - {self.user.username}"